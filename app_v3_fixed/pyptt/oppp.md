nous allons parler d'un concept fondamental dans le développement embarqué : la compilation croisée.
Définition
La compilation croisée, ou cross compilation, est le processus qui consiste à compiler un programme sur une machine appelée machine hôte — par exemple un PC Linux x86-64 — afin de produire un exécutable destiné à fonctionner sur une architecture complètement différente, appelée machine cible, comme un microcontrôleur ARM Cortex-M.
Comment ça fonctionne ?
Sur la machine hôte, le développeur écrit son code source en C ou C++. Il utilise ensuite un compilateur croisé — par exemple arm-none-eabi-gcc — qui tourne sur le PC mais génère des instructions binaires pour l'ARM. Le fichier .elf produit est ensuite chargé sur le microcontrôleur via un câble de débogage.
Pourquoi l'utilise-t-on ?
Premièrement, les systèmes embarqués n'ont pas assez de mémoire RAM pour faire tourner un compilateur eux-mêmes. Deuxièmement, compiler sur un PC est cent fois plus rapide qu'on ne pourrait le faire sur la cible. Troisièmement, depuis un seul poste de travail, on peut produire des binaires pour ARM, RISC-V, MIPS — toutes les architectures dont on a besoin.
Conclusion
En résumé, la compilation croisée est le pont entre l'environnement de développement confortable du PC et le système embarqué contraint en ressources. C'est un outil indispensable pour tout ingénieur en systèmes embarqués