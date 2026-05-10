from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

prs = Presentation()
prs.slide_width = Inches(13.33)
prs.slide_height = Inches(7.5)

DARK = RGBColor(0x1A,0x1A,0x2E)
BLUE = RGBColor(0x0F,0x3C,0x96)
ORANGE = RGBColor(0xFF,0x6B,0x35)
WHITE = RGBColor(0xFF,0xFF,0xFF)
GRAY = RGBColor(0xCC,0xCC,0xDD)
GREEN = RGBColor(0x2E,0xCC,0x71)

def tb(slide, text, l, t, w, h, size=16, bold=False, color=WHITE, align=PP_ALIGN.LEFT):
    box = slide.shapes.add_textbox(l, t, w, h)
    box.text_frame.word_wrap = True
    for i, line in enumerate(text.split('\n')):
        p = box.text_frame.paragraphs[0] if i==0 else box.text_frame.add_paragraph()
        p.text = line; p.alignment = align
        if p.runs:
            p.runs[0].font.size = Pt(size)
            p.runs[0].font.bold = bold
            p.runs[0].font.color.rgb = color

def bg(slide, color=DARK):
    f = slide.background.fill; f.solid(); f.fore_color.rgb = color

def rect(slide, l, t, w, h, color):
    s = slide.shapes.add_shape(1, l, t, w, h)
    s.fill.solid(); s.fill.fore_color.rgb = color; s.line.fill.background()

# === SLIDE 1: Title ===
s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s)
rect(s, 0, 0, prs.slide_width, Inches(0.12), ORANGE)
tb(s,"Cross Compilation",Inches(1),Inches(2),Inches(11),Inches(1.3),52,True,WHITE,PP_ALIGN.CENTER)
tb(s,"Definition · Diagram · Use Cases · French Speech",Inches(1),Inches(3.4),Inches(11),Inches(0.6),20,False,GRAY,PP_ALIGN.CENTER)
tb(s,"Week 12 — Embedded Systems & Toolchain",Inches(1),Inches(4.2),Inches(11),Inches(0.5),15,False,ORANGE,PP_ALIGN.CENTER)

# === SLIDE 2: Definition ===
s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s)
rect(s,0,0,prs.slide_width,Inches(0.1),ORANGE)
tb(s,"Definition",Inches(0.5),Inches(0.2),Inches(12),Inches(0.7),34,True,ORANGE)
rect(s,Inches(0.5),Inches(1.1),Inches(12.3),Inches(2.0),BLUE)
tb(s,"Cross Compilation is the process of compiling source code on one machine\n(HOST) to generate an executable for a DIFFERENT architecture (TARGET).\n\nExample: Compile on x86_64 Linux PC → produce binary for ARM Cortex-M MCU.",Inches(0.7),Inches(1.2),Inches(11.9),Inches(1.8),17,False,WHITE)
terms=[("🖥 Host Machine","The PC where you compile\ne.g., x86_64 Linux"),("📟 Target Machine","The embedded device\ne.g., ARM Cortex-M"),("⚙ Cross Compiler","Runs on host, outputs\nfor target: arm-none-eabi-gcc")]
for i,(title,desc) in enumerate(terms):
    x=Inches(0.4+i*4.3)
    rect(s,x,Inches(3.4),Inches(4.1),Inches(2.8),RGBColor(0x16,0x21,0x3E))
    tb(s,title,x+Inches(0.1),Inches(3.5),Inches(3.9),Inches(0.5),15,True,ORANGE)
    tb(s,desc,x+Inches(0.1),Inches(4.1),Inches(3.9),Inches(0.9),13,False,GRAY)

# === SLIDE 3: Diagram ===
s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s)
rect(s,0,0,prs.slide_width,Inches(0.1),ORANGE)
tb(s,"Cross Compilation — Diagram",Inches(0.5),Inches(0.2),Inches(12),Inches(0.7),34,True,ORANGE)
boxes=[(Inches(0.4),RGBColor(0x15,0x65,0xC0),"📄\nSOURCE CODE\n(C / C++ files)"),(Inches(4.7),RGBColor(0xBF,0x36,0x0C),"⚙\nCROSS COMPILER\narm-none-eabi-gcc"),(Inches(9.0),RGBColor(0x1B,0x5E,0x20),"📟\nTARGET BINARY\n(.elf / .bin for ARM)")]
for x,color,label in boxes:
    rect(s,x,Inches(1.6),Inches(3.9),Inches(2.9),color)
    tb(s,label,x+Inches(0.1),Inches(1.7),Inches(3.7),Inches(2.7),15,True,WHITE,PP_ALIGN.CENTER)
for ax in [Inches(4.35),Inches(8.65)]:
    tb(s,"▶",ax,Inches(2.7),Inches(0.5),Inches(0.6),30,True,ORANGE,PP_ALIGN.CENTER)
rect(s,Inches(0.4),Inches(5.2),Inches(12.5),Inches(1.0),BLUE)
tb(s,"💡 Host and Target have DIFFERENT instruction sets — the cross compiler bridges this gap.",Inches(0.6),Inches(5.3),Inches(12.2),Inches(0.8),14,False,WHITE)

# === SLIDE 4: Why? ===
s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s)
rect(s,0,0,prs.slide_width,Inches(0.1),ORANGE)
tb(s,"Why Use Cross Compilation?",Inches(0.5),Inches(0.2),Inches(12),Inches(0.7),34,True,ORANGE)
reasons=[("🔋 Limited Target Resources","Embedded MCUs have no OS and too little RAM/CPU to run a compiler themselves."),("⚡ Faster Build Times","Host machines are 10–100× more powerful — compilation is much faster."),("🎯 Multi-Architecture","One workstation produces binaries for ARM, RISC-V, MIPS, x86 simultaneously."),("🛠 Early Development","Software is compiled before target hardware is available — testing via emulation."),("🔄 CI/CD Pipelines","x86 build servers cross-compile for all embedded targets automatically.")]
for i,(title,desc) in enumerate(reasons):
    row=i//2; col=i%2
    x=Inches(0.4+col*6.5); y=Inches(1.1+row*1.85)
    if i==4: x=Inches(3.4)
    rect(s,x,y,Inches(6.1),Inches(1.65),RGBColor(0x0F,0x21,0x44))
    tb(s,title,x+Inches(0.15),y+Inches(0.1),Inches(5.8),Inches(0.5),15,True,GREEN)
    tb(s,desc,x+Inches(0.15),y+Inches(0.6),Inches(5.8),Inches(0.85),13,False,GRAY)

# === SLIDE 5: French Speech ===
s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s)
rect(s,0,0,prs.slide_width,Inches(0.1),RGBColor(0x00,0x55,0xA4))
tb(s,"🇫🇷  Discours — La Compilation Croisée",Inches(0.5),Inches(0.2),Inches(12),Inches(0.7),30,True,RGBColor(0xFF,0xD7,0x00))
parts=[("Introduction","Bonjour à tous. Nous allons aborder un concept fondamental du développement embarqué : la compilation croisée."),("Définition","La compilation croisée consiste à compiler un programme sur une machine hôte (PC Linux x86_64) pour produire un exécutable destiné à une architecture cible différente, comme un microcontrôleur ARM Cortex-M."),("Pourquoi l'utilise-t-on ?","Les systèmes embarqués manquent de ressources pour compiler leur propre code. Elle permet des compilations rapides sur machine puissante et rend possible le développement avant que le matériel soit disponible."),("Conclusion","La compilation croisée est indispensable dans tout projet embarqué. Elle constitue le pont entre l'environnement de développement et le système final déployé. Merci.")]
for i,(title,text) in enumerate(parts):
    y=Inches(1.05+i*1.5)
    rect(s,Inches(0.3),y,Inches(0.1),Inches(1.1),RGBColor(0xFF,0xD7,0x00))
    tb(s,title,Inches(0.6),y,Inches(4),Inches(0.45),15,True,RGBColor(0xFF,0xD7,0x00))
    tb(s,text,Inches(0.6),y+Inches(0.48),Inches(12.3),Inches(0.9),13,False,GRAY)

prs.save("Cross_Compilation_W12.pptx")
print("✅ Done! File: Cross_Compilation_W12.pptx")