from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

prs = Presentation()
prs.slide_width = Inches(13.33)
prs.slide_height = Inches(7.5)

DARK   = RGBColor(0x1A,0x1A,0x2E)
BLUE   = RGBColor(0x0F,0x3C,0x96)
ORANGE = RGBColor(0xFF,0x6B,0x35)
WHITE  = RGBColor(0xFF,0xFF,0xFF)
GRAY   = RGBColor(0xCC,0xCC,0xDD)
GREEN  = RGBColor(0x2E,0xCC,0x71)
YELLOW = RGBColor(0xFF,0xD7,0x00)
FR_BLUE= RGBColor(0x00,0x55,0xA4)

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

# === DIAPO 1 : Titre ===
s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s)
rect(s, 0, 0, prs.slide_width, Inches(0.12), ORANGE)
tb(s,"La Compilation Croisée",Inches(1),Inches(1.8),Inches(11),Inches(1.3),48,True,WHITE,PP_ALIGN.CENTER)
tb(s,"Définition · Diagramme · Cas d'usage · Discours",Inches(1),Inches(3.3),Inches(11),Inches(0.6),20,False,GRAY,PP_ALIGN.CENTER)
tb(s,"Semaine 12 — Systèmes Embarqués & Chaîne d'outils",Inches(1),Inches(4.2),Inches(11),Inches(0.5),15,False,ORANGE,PP_ALIGN.CENTER)

# === DIAPO 2 : Définition ===
s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s)
rect(s,0,0,prs.slide_width,Inches(0.1),ORANGE)
tb(s,"Définition",Inches(0.5),Inches(0.2),Inches(12),Inches(0.7),34,True,ORANGE)
rect(s,Inches(0.5),Inches(1.1),Inches(12.3),Inches(2.0),BLUE)
tb(s,"La compilation croisée est le processus de compilation du code source sur une machine\n(HÔTE) afin de générer un exécutable pour une architecture DIFFÉRENTE (CIBLE).\n\nExemple : Compiler sur un PC Linux x86_64 → produire un binaire pour un MCU ARM Cortex-M.",Inches(0.7),Inches(1.2),Inches(11.9),Inches(1.8),17,False,WHITE)
termes=[("🖥 Machine Hôte","Le PC où l'on compile\nex. : Linux x86_64"),("📟 Machine Cible","Le dispositif embarqué\nex. : ARM Cortex-M"),("⚙ Compilateur Croisé","Tourne sur l'hôte, génère\ndu code pour la cible : arm-none-eabi-gcc")]
for i,(titre,desc) in enumerate(termes):
    x=Inches(0.4+i*4.3)
    rect(s,x,Inches(3.4),Inches(4.1),Inches(2.8),RGBColor(0x16,0x21,0x3E))
    tb(s,titre,x+Inches(0.1),Inches(3.5),Inches(3.9),Inches(0.5),15,True,ORANGE)
    tb(s,desc,x+Inches(0.1),Inches(4.1),Inches(3.9),Inches(0.9),13,False,GRAY)

# === DIAPO 3 : Diagramme ===
s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s)
rect(s,0,0,prs.slide_width,Inches(0.1),ORANGE)
tb(s,"Compilation Croisée — Diagramme",Inches(0.5),Inches(0.2),Inches(12),Inches(0.7),34,True,ORANGE)
boites=[
    (Inches(0.4), RGBColor(0x15,0x65,0xC0), "📄\nCODE SOURCE\n(fichiers C / C++)"),
    (Inches(4.7), RGBColor(0xBF,0x36,0x0C), "⚙\nCOMPILATEUR CROISÉ\narm-none-eabi-gcc"),
    (Inches(9.0), RGBColor(0x1B,0x5E,0x20), "📟\nBINAIRE CIBLE\n(.elf / .bin pour ARM)")
]
for x,couleur,label in boites:
    rect(s,x,Inches(1.6),Inches(3.9),Inches(2.9),couleur)
    tb(s,label,x+Inches(0.1),Inches(1.7),Inches(3.7),Inches(2.7),15,True,WHITE,PP_ALIGN.CENTER)
for ax in [Inches(4.35),Inches(8.65)]:
    tb(s,"▶",ax,Inches(2.7),Inches(0.5),Inches(0.6),30,True,ORANGE,PP_ALIGN.CENTER)
rect(s,Inches(0.4),Inches(5.2),Inches(12.5),Inches(1.0),BLUE)
tb(s,"💡 L'hôte et la cible utilisent des jeux d'instructions DIFFÉRENTS — le compilateur croisé fait le pont.",Inches(0.6),Inches(5.3),Inches(12.2),Inches(0.8),14,False,WHITE)

# === DIAPO 4 : Pourquoi ? ===
s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s)
rect(s,0,0,prs.slide_width,Inches(0.1),ORANGE)
tb(s,"Pourquoi utiliser la compilation croisée ?",Inches(0.5),Inches(0.2),Inches(12),Inches(0.7),34,True,ORANGE)
raisons=[
    ("🔋 Ressources limitées sur la cible","Les MCU embarqués n'ont pas assez de RAM/CPU pour faire tourner un compilateur."),
    ("⚡ Compilation plus rapide","Les PC hôtes sont 10 à 100× plus puissants — la compilation est bien plus rapide."),
    ("🎯 Multi-architecture","Un seul poste produit des binaires pour ARM, RISC-V, MIPS, x86 simultanément."),
    ("🛠 Développement anticipé","Le logiciel est compilé avant que le matériel cible soit disponible — tests par émulation."),
    ("🔄 Pipelines CI/CD","Les serveurs x86 compilent automatiquement pour toutes les cibles embarquées.")
]
for i,(titre,desc) in enumerate(raisons):
    row=i//2; col=i%2
    x=Inches(0.4+col*6.5); y=Inches(1.1+row*1.85)
    if i==4: x=Inches(3.4)
    rect(s,x,y,Inches(6.1),Inches(1.65),RGBColor(0x0F,0x21,0x44))
    tb(s,titre,x+Inches(0.15),y+Inches(0.1),Inches(5.8),Inches(0.5),15,True,GREEN)
    tb(s,desc,x+Inches(0.15),y+Inches(0.6),Inches(5.8),Inches(0.85),13,False,GRAY)

# === DIAPO 5 : Discours en français ===
s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s)
rect(s,0,0,prs.slide_width,Inches(0.1),FR_BLUE)
tb(s,"🇫🇷  Discours — La Compilation Croisée",Inches(0.5),Inches(0.2),Inches(12),Inches(0.7),30,True,YELLOW)
parties=[
    ("Introduction",
     "Bonjour à tous. Aujourd'hui, nous allons aborder un concept fondamental du développement embarqué : la compilation croisée."),
    ("Définition",
     "La compilation croisée consiste à compiler un programme sur une machine hôte — un PC Linux x86_64 — pour produire un exécutable destiné à une architecture cible différente, comme un microcontrôleur ARM Cortex-M."),
    ("Pourquoi l'utilise-t-on ?",
     "Les systèmes embarqués manquent de ressources pour compiler leur propre code. Elle permet des compilations rapides sur machine puissante et rend possible le développement avant que le matériel soit disponible."),
    ("Conclusion",
     "La compilation croisée est indispensable dans tout projet embarqué. Elle constitue le pont entre l'environnement de développement et le système final déployé. Merci de votre attention.")
]
for i,(titre,texte) in enumerate(parties):
    y=Inches(1.05+i*1.5)
    rect(s,Inches(0.3),y,Inches(0.1),Inches(1.1),YELLOW)
    tb(s,titre,Inches(0.6),y,Inches(4),Inches(0.45),15,True,YELLOW)
    tb(s,texte,Inches(0.6),y+Inches(0.48),Inches(12.3),Inches(0.9),13,False,GRAY)

prs.save("Compilation_Croisee_S12.pptx")
print("✅ Fichier créé : Compilation_Croisee_S12.pptx")