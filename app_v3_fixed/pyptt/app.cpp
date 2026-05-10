// http_client.h
#ifndef HTTP_CLIENT_H
#define HTTP_CLIENT_H

#include <string>
#include <functional>
#include <memory>
#include <future>
#include <vector>
#include <queue>
#include <thread>
#include <mutex>
#include <condition_variable>
#include <atomic>

#ifdef _WIN32
    #include <winsock2.h>
    #include <ws2tcpip.h>
    #pragma comment(lib, "ws2_32.lib")
#else
    #include <sys/socket.h>
    #include <netinet/in.h>
    #include <arpa/inet.h>
    #include <netdb.h>
    #include <unistd.h>
    #define SOCKET int
    #define INVALID_SOCKET -1
    #define SOCKET_ERROR -1
#endif

#include <sstream>
#include <map>
#include <cstring>
#include <memory.h>

class ThreadPool {
public:
    ThreadPool(size_t numThreads);
    ~ThreadPool();
    
    template<typename F, typename... Args>
    auto enqueue(F&& f, Args&&... args) -> std::future<typename std::result_of<F(Args...)>::type>;
    
private:
    std::vector<std::thread> workers;
    std::queue<std::function<void()>> tasks;
    std::mutex queueMutex;
    std::condition_variable condition;
    std::atomic<bool> stop;
};

template<typename F, typename... Args>
auto ThreadPool::enqueue(F&& f, Args&&... args) -> std::future<typename std::result_of<F(Args...)>::type> {
    using return_type = typename std::result_of<F(Args...)>::type;
    
    auto task = std::make_shared<std::packaged_task<return_type()>>(
        std::bind(std::forward<F>(f), std::forward<Args>(args)...)
    );
    
    std::future<return_type> res = task->get_future();
    
    {
        std::unique_lock<std::mutex> lock(queueMutex);
        if (stop) {
            throw std::runtime_error("enqueue on stopped ThreadPool");
        }
        tasks.emplace([task](){ (*task)(); });
    }
    
    condition.notify_one();
    return res;
}

struct HttpResponse {
    int statusCode;
    std::string statusMessage;
    std::map<std::string, std::string> headers;
    std::string body;
    bool success;
    std::string errorMessage;
    
    HttpResponse() : statusCode(0), success(false) {}
    
    std::string toString() const {
        std::stringstream ss;
        ss << "HTTP " << statusCode << " " << statusMessage << "\n";
        for (const auto& header : headers) {
            ss << header.first << ": " << header.second << "\n";
        }
        ss << "\n" << body;
        return ss.str();
    }
};

class HttpClient {
public:
    HttpClient();
    ~HttpClient();
    
    void setTimeout(int seconds);
    
    HttpResponse get(const std::string& url);
    HttpResponse post(const std::string& url, const std::string& data, const std::string& contentType = "application/x-www-form-urlencoded");
    HttpResponse put(const std::string& url, const std::string& data);
    HttpResponse del(const std::string& url);
    
private:
    int timeoutSeconds;
    
    struct ParsedUrl {
        std::string protocol;
        std::string host;
        std::string path;
        int port;
    };
    
    ParsedUrl parseUrl(const std::string& url);
    SOCKET createSocket(const std::string& host, int port);
    std::string buildRequest(const std::string& method, const std::string& path, const std::string& host, 
                            const std::string& body = "", const std::string& contentType = "");
    HttpResponse parseResponse(const std::string& response);
    HttpResponse sendRequest(const std::string& request, const std::string& host, int port);
    
#ifdef _WIN32
    WSADATA wsaData;
    bool winsockInitialized;
#endif
};

// http_client.cpp
#include "http_client.h"
#include <algorithm>
#include <regex>
#include <chrono>

// ThreadPool Implementation
ThreadPool::ThreadPool(size_t numThreads) : stop(false) {
    for (size_t i = 0; i < numThreads; ++i) {
        workers.emplace_back([this] {
            while (true) {
                std::function<void()> task;
                {
                    std::unique_lock<std::mutex> lock(this->queueMutex);
                    this->condition.wait(lock, [this] { 
                        return this->stop || !this->tasks.empty(); 
                    });
                    
                    if (this->stop && this->tasks.empty()) {
                        return;
                    }
                    
                    task = std::move(this->tasks.front());
                    this->tasks.pop();
                }
                task();
            }
        });
    }
}

ThreadPool::~ThreadPool() {
    stop = true;
    condition.notify_all();
    for (std::thread &worker : workers) {
        if (worker.joinable()) {
            worker.join();
        }
    }
}

// HttpClient Implementation
HttpClient::HttpClient() : timeoutSeconds(30) {
#ifdef _WIN32
    winsockInitialized = (WSAStartup(MAKEWORD(2, 2), &wsaData) == 0);
#else
    // No initialization needed for POSIX
#endif
}

HttpClient::~HttpClient() {
#ifdef _WIN32
    if (winsockInitialized) {
        WSACleanup();
    }
#endif
}

void HttpClient::setTimeout(int seconds) {
    timeoutSeconds = seconds;
}

HttpClient::ParsedUrl HttpClient::parseUrl(const std::string& url) {
    ParsedUrl result;
    result.protocol = "http";
    result.port = 80;
    result.path = "/";
    
    std::regex urlRegex(R"(^(https?):\/\/([^\/:]+)(?::(\d+))?(.*)?)");
    std::smatch match;
    
    if (std::regex_match(url, match, urlRegex)) {
        if (match[1].matched) result.protocol = match[1].str();
        if (match[2].matched) result.host = match[2].str();
        if (match[3].matched) result.port = std::stoi(match[3].str());
        else if (result.protocol == "https") result.port = 443;
        
        if (match[4].matched && !match[4].str().empty()) {
            result.path = match[4].str();
        } else {
            result.path = "/";
        }
    } else {
        result.host = url;
    }
    
    return result;
}

SOCKET HttpClient::createSocket(const std::string& host, int port) {
#ifdef _WIN32
    SOCKET sock = socket(AF_INET, SOCK_STREAM, 0);
    if (sock == INVALID_SOCKET) return INVALID_SOCKET;
#else
    SOCKET sock = socket(AF_INET, SOCK_STREAM, 0);
    if (sock == INVALID_SOCKET) return INVALID_SOCKET;
#endif
    
    struct hostent* server = gethostbyname(host.c_str());
    if (server == nullptr) {
#ifdef _WIN32
        closesocket(sock);
#else
        close(sock);
#endif
        return INVALID_SOCKET;
    }
    
    struct sockaddr_in serverAddr;
    memset(&serverAddr, 0, sizeof(serverAddr));
    serverAddr.sin_family = AF_INET;
    memcpy(&serverAddr.sin_addr.s_addr, server->h_addr, server->h_length);
    serverAddr.sin_port = htons(port);
    
    // Set timeout
#ifdef _WIN32
    int timeout = timeoutSeconds * 1000;
    setsockopt(sock, SOL_SOCKET, SO_RCVTIMEO, (char*)&timeout, sizeof(timeout));
    setsockopt(sock, SOL_SOCKET, SO_SNDTIMEO, (char*)&timeout, sizeof(timeout));
#else
    struct timeval tv;
    tv.tv_sec = timeoutSeconds;
    tv.tv_usec = 0;
    setsockopt(sock, SOL_SOCKET, SO_RCVTIMEO, (const char*)&tv, sizeof(tv));
    setsockopt(sock, SOL_SOCKET, SO_SNDTIMEO, (const char*)&tv, sizeof(tv));
#endif
    
    if (connect(sock, (struct sockaddr*)&serverAddr, sizeof(serverAddr)) < 0) {
#ifdef _WIN32
        closesocket(sock);
#else
        close(sock);
#endif
        return INVALID_SOCKET;
    }
    
    return sock;
}

std::string HttpClient::buildRequest(const std::string& method, const std::string& path, 
                                    const std::string& host, const std::string& body,
                                    const std::string& contentType) {
    std::stringstream request;
    request << method << " " << path << " HTTP/1.1\r\n";
    request << "Host: " << host << "\r\n";
    request << "User-Agent: C++ HttpClient/1.0\r\n";
    request << "Accept: */*\r\n";
    request << "Connection: close\r\n";
    
    if (!body.empty()) {
        request << "Content-Type: " << contentType << "\r\n";
        request << "Content-Length: " << body.length() << "\r\n";
    }
    
    request << "\r\n";
    if (!body.empty()) {
        request << body;
    }
    
    return request.str();
}

HttpResponse HttpClient::parseResponse(const std::string& response) {
    HttpResponse result;
    std::stringstream ss(response);
    std::string line;
    
    // Parse status line
    if (std::getline(ss, line)) {
        std::regex statusRegex(R"(HTTP\/\d\.\d (\d+) (.*))");
        std::smatch match;
        if (std::regex_match(line, match, statusRegex)) {
            result.statusCode = std::stoi(match[1].str());
            result.statusMessage = match[2].str();
            result.success = (result.statusCode >= 200 && result.statusCode < 300);
        }
    }
    
    // Parse headers
    while (std::getline(ss, line) && line != "\r") {
        size_t colonPos = line.find(':');
        if (colonPos != std::string::npos) {
            std::string key = line.substr(0, colonPos);
            std::string value = line.substr(colonPos + 1);
            
            // Trim whitespace
            value.erase(0, value.find_first_not_of(" \t"));
            value.erase(value.find_last_not_of(" \t\r\n") + 1);
            
            result.headers[key] = value;
        }
    }
    
    // Parse body
    std::stringstream bodyStream;
    bodyStream << ss.rdbuf();
    result.body = bodyStream.str();
    
    // Remove trailing newline
    if (!result.body.empty() && result.body.back() == '\n') {
        result.body.pop_back();
    }
    
    return result;
}

HttpResponse HttpClient::sendRequest(const std::string& request, const std::string& host, int port) {
    HttpResponse result;
    SOCKET sock = createSocket(host, port);
    
    if (sock == INVALID_SOCKET) {
        result.success = false;
        result.errorMessage = "Failed to create socket or connect to host";
        return result;
    }
    
    // Send request
    int sent = send(sock, request.c_str(), request.length(), 0);
    if (sent == SOCKET_ERROR) {
        result.success = false;
        result.errorMessage = "Failed to send request";
#ifdef _WIN32
        closesocket(sock);
#else
        close(sock);
#endif
        return result;
    }
    
    // Receive response
    char buffer[4096];
    std::string response;
    int bytesReceived;
    
    while ((bytesReceived = recv(sock, buffer, sizeof(buffer) - 1, 0)) > 0) {
        buffer[bytesReceived] = '\0';
        response += buffer;
    }
    
#ifdef _WIN32
    closesocket(sock);
#else
    close(sock);
#endif
    
    result = parseResponse(response);
    return result;
}

HttpResponse HttpClient::get(const std::string& url) {
    ParsedUrl parsed = parseUrl(url);
    std::string request = buildRequest("GET", parsed.path, parsed.host);
    return sendRequest(request, parsed.host, parsed.port);
}

HttpResponse HttpClient::post(const std::string& url, const std::string& data, const std::string& contentType) {
    ParsedUrl parsed = parseUrl(url);
    std::string request = buildRequest("POST", parsed.path, parsed.host, data, contentType);
    return sendRequest(request, parsed.host, parsed.port);
}

HttpResponse HttpClient::put(const std::string& url, const std::string& data) {
    ParsedUrl parsed = parseUrl(url);
    std::string request = buildRequest("PUT", parsed.path, parsed.host, data);
    return sendRequest(request, parsed.host, parsed.port);
}

HttpResponse HttpClient::del(const std::string& url) {
    ParsedUrl parsed = parseUrl(url);
    std::string request = buildRequest("DELETE", parsed.path, parsed.host);
    return sendRequest(request, parsed.host, parsed.port);
}

// main.cpp - Example usage
#include <iostream>
#include <vector>
#include <chrono>

int main() {
    // Initialize Winsock on Windows
#ifdef _WIN32
    WSADATA wsaData;
    if (WSAStartup(MAKEWORD(2, 2), &wsaData) != 0) {
        std::cerr << "WSAStartup failed" << std::endl;
        return 1;
    }
#endif
    
    // Create thread pool with 4 threads
    ThreadPool pool(4);
    std::vector<std::future<HttpResponse>> futures;
    
    // Create HTTP client (thread-safe to share among threads)
    auto client = std::make_shared<HttpClient>();
    client->setTimeout(10);
    
    std::cout << "=== Thread-Safe HTTP Client Example ===\n\n";
    
    // Example 1: Single GET request
    std::cout << "1. Single GET Request:\n";
    auto future1 = pool.enqueue([client]() {
        return client->get("http://httpbin.org/get");
    });
    
    HttpResponse response1 = future1.get();
    if (response1.success) {
        std::cout << "Status: " << response1.statusCode << " " << response1.statusMessage << "\n";
        std::cout << "Body preview: " << response1.body.substr(0, 200) << "...\n\n";
    } else {
        std::cout << "Error: " << response1.errorMessage << "\n\n";
    }
    
    // Example 2: Multiple concurrent requests
    std::cout << "2. Multiple Concurrent Requests:\n";
    std::vector<std::string> urls = {
        "http://httpbin.org/get?id=1",
        "http://httpbin.org/get?id=2",
        "http://httpbin.org/get?id=3",
        "http://httpbin.org/get?id=4",
        "http://httpbin.org/get?id=5"
    };
    
    auto start = std::chrono::steady_clock::now();
    
    for (const auto& url : urls) {
        futures.push_back(pool.enqueue([client, url]() {
            return client->get(url);
        }));
    }
    
    int successCount = 0;
    for (auto& future : futures) {
        HttpResponse response = future.get();
        if (response.success) {
            successCount++;
        }
    }
    
    auto end = std::chrono::steady_clock::now();
    auto duration = std::chrono::duration_cast<std::chrono::milliseconds>(end - start);
    
    std::cout << "Completed " << successCount << "/" << urls.size() << " requests in " 
              << duration.count() << "ms\n\n";
    
    // Example 3: POST request
    std::cout << "3. POST Request:\n";
    auto futurePost = pool.enqueue([client]() {
        std::string jsonData = R"({"name":"John Doe","age":30})";
        return client->post("http://httpbin.org/post", jsonData, "application/json");
    });
    
    HttpResponse postResponse = futurePost.get();
    if (postResponse.success) {
        std::cout << "POST Status: " << postResponse.statusCode << "\n";
        std::cout << "POST Response preview: " << postResponse.body.substr(0, 200) << "...\n\n";
    }
    
    // Example 4: PUT request
    std::cout << "4. PUT Request:\n";
    auto futurePut = pool.enqueue([client]() {
        std::string data = "updated_data=12345";
        return client->put("http://httpbin.org/put", data);
    });
    
    HttpResponse putResponse = futurePut.get();
    if (putResponse.success) {
        std::cout << "PUT Status: " << putResponse.statusCode << "\n";
        std::cout << "PUT Response preview: " << putResponse.body.substr(0, 200) << "...\n\n";
    }
    
    // Example 5: DELETE request
    std::cout << "5. DELETE Request:\n";
    auto futureDelete = pool.enqueue([client]() {
        return client->del("http://httpbin.org/delete");
    });
    
    HttpResponse deleteResponse = futureDelete.get();
    if (deleteResponse.success) {
        std::cout << "DELETE Status: " << deleteResponse.statusCode << "\n";
        std::cout << "DELETE Response preview: " << deleteResponse.body.substr(0, 200) << "...\n\n";
    }
    
    // Example 6: Error handling
    std::cout << "6. Error Handling (Invalid URL):\n";
    auto futureError = pool.enqueue([client]() {
        return client->get("http://invalidurlexample.com:9999/test");
    });
    
    HttpResponse errorResponse = futureError.get();
    if (!errorResponse.success) {
        std::cout << "Expected error: " << errorResponse.errorMessage << "\n";
    }
    
    std::cout << "\n=== All requests completed ===" << std::endl;
    
#ifdef _WIN32
    WSACleanup();
#endif
    
    return 0;
}