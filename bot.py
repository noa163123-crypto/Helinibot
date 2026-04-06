import asyncio
import logging
import os
import io
import base64
import threading
import requests
from statistics import mean
from flask import Flask, request as flask_request
import google.generativeai as genai
import PIL.Image
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, Message
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ConversationHandler,
    ContextTypes,
    filters
)

logging.basicConfig(level=logging.INFO)

PHOTO, DESCRIPTION, HASHTAGS, GENERATE_ANNONCE = range(4)

EBOOK_CONTENT = """

⸻

## 💸 GUIDE VINTED – ACHAT / REVENTE (VERSION PRO ULTIME)

⸻

🧠 1. MENTALITÉ (base indispensable)

Tu ne fais pas du shopping, tu fais du business.

👉 Chaque décision doit répondre à :
• Est-ce que ça se revend vite ?
• Est-ce que j'ai une marge ?
• Est-ce que la demande est réelle ?

💡 Objectif :
➡️ rotation rapide + cash flow constant
➡️ réinvestir en boucle

⸻

📊 2. CRITÈRES D'ACHAT (CHECKLIST PRO)

Avant d'acheter :

✅ Produit déjà vendu sur la plateforme
✅ Prix achat < 50% du prix de revente
✅ Demande active
✅ Revente possible en moins de 7 jours

👉 Si un critère manque → tu passes

⸻

🔍 3. RECHERCHE EFFICACE

🔥 Fautes d'orthographe (très puissant)

Exemples :
• Nik → Nike
• Adiddas → Adidas
• Lacost → Lacoste

➡️ moins de concurrence, prix plus bas

⸻

🔥 Filtres
• Trier : "plus récent"
• Prix max : 10–20€
• Taille : M / L (plus liquide)

⸻

🔥 Analyse marché

Toujours vérifier les "articles vendus" pour connaître le vrai prix.

⸻

🔥 Recherche mots-clés

Ajoute :
• vintage
• oversize
• streetwear
• y2k
• baggy

Ex :
"Nike hoodie vintage oversize"

⸻

🏷️ 4. MARQUES À PRIORISER

Focus sur marques à forte demande :
• Nike
• Adidas
• The North Face
• Ralph Lauren
• Lacoste
• Carhartt
• Patagonia
• Levi's

💡 Pourquoi :
➡️ forte reconnaissance + revente rapide

⸻

👕 5. PRODUITS LES PLUS RENTABLES

🔥 Top catégories :
• Hoodies oversize
• Vestes / polaires
• Jeans baggy / Levi's
• Maillots de foot
• Sweatshirts logo

👉 Priorité aux tailles M / L et logos visibles

⸻

💰 6. STRATÉGIE DE PRIX

Méthode :
1. Chercher produit
2. Vérifier "vendus"
3. Se positionner légèrement en dessous ou moyenne marché

💡 Exemple :
• marché : 20–30€
• prix : 27€ négociable

⸻

📸 7. ANNONCE OPTIMISÉE

Photos :
• fond neutre
• lumière naturelle
• plusieurs angles
• photo portée si possible

⸻

Titre :

➡️ Marque + type + couleur + fit + taille

Ex :
"Nike hoodie gris oversize vintage taille L"

⸻

Description :
• état
• taille
• coupe
• style

Ex :
"Très bon état, taille L, coupe oversize, style streetwear, logo visible."

⸻

⚡ 8. OPTIMISATION VISIBILITÉ

Vinted favorise :
• annonces récentes
• vendeurs actifs
• réponses rapides

👉 Donc :
• répondre vite
• republier
• rester actif

⸻

🔁 9. STRATÉGIE D'ACHAT

🔥 Négociation :
• proposer -20% à -40%

🔥 Lots :
• acheter plusieurs articles pour réduire le prix

🔥 Sniping :
• acheter rapidement les bonnes affaires

⸻

📦 10. STRATÉGIE DE REVENTE

Process :
1. Achat
2. Photos propres
3. Publication optimisée
4. Réponse rapide
5. Vente
6. Réinvestissement

⸻

📈 11. PLAN 30€ → 100€

Étape 1 :
• acheter 3 articles à ~10€

Étape 2 :
• revendre 20–30€ chacun

👉 total : 60–90€

Étape 3 :
• réinvestir
• augmenter volume

⸻

🚀 12. SCALING

Quand tu progresses :
• plus d'articles
• plus de niches
• rotation constante

💡 Objectif :
➡️ stock actif qui génère des ventes en continu

⸻

🧠 13. TECHNIQUES AVANCÉES

🔥 Rebranding
Transformer perception produit :
• pull banal → "vintage Y2K streetwear"

🔥 Arbitrage
Acheter sous marché → revendre prix marché

🔥 Bundle flipping
Acheter lots → revendre à l'unité

🔥 Psychologie acheteur
Les gens achètent :
• marques connues
• produits simples
• articles tendance

⸻

📊 14. KPI À SUIVRE
• temps de vente
• marge par article
• taux de conversion
• vues / likes
• rotation du stock

⸻

💬 15. SCRIPT DE NÉGOCIATION

Offre :
"Salut, je suis intéressé, tu pourrais accepter [prix] ? Je peux acheter rapidement 👍"

Lot :
"Si je prends plusieurs articles, tu peux faire un prix ?"

⸻

🧾 16. RECHERCHES À UTILISER

Exemples :
• "Nike hoodie vintage"
• "Ralph Lauren pull"
• "Levi's 501"
• "Adiddas hoodie"

Ajoute :
• vintage
• oversize
• streetwear
• y2k

⸻

🔥 17. ROUTINE QUOTIDIENNE

Matin :
• recherche deals

Midi :
• négociations

Soir :
• achats + publication + optimisation

⸻

💀 18. ERREURS À ÉVITER

❌ acheter sans analyser
❌ mauvais pricing
❌ photos faibles
❌ être lent
❌ stock mort
❌ ignorer les "vendus"

⸻

🧩 19. FORMULE SIMPLE

👉 Profit = (prix de vente – prix d'achat – frais)

💡 Objectif :
➡️ multiplier les cycles, pas juste les marges

⸻

🏁 CONCLUSION

Le système complet repose sur :

➡️ bonne recherche
➡️ achat sous prix
➡️ annonces optimisées
➡️ vente rapide
➡️ réinvestissement

⸻

💡 Si tu appliques sérieusement ce guide, tu passes d'un petit capital à une vraie activité rentable en créant une boucle d'achat/revente efficace.

⸻
"""

gemini_api_key = os.environ.get("GEMINI_API_KEY", "")
if gemini_api_key:
    genai.configure(api_key=gemini_api_key)
gemini_model = genai.GenerativeModel("gemini-1.5-flash")

def track_msg(context: ContextTypes.DEFAULT_TYPE, msg: Message):
    if "bot_msgs" not in context.user_data:
        context.user_data["bot_msgs"] = []
    context.user_data["bot_msgs"].append(msg)

async def delete_all_bot_msgs(context: ContextTypes.DEFAULT_TYPE):
    msgs = context.user_data.get("bot_msgs", [])
    for msg in msgs:
        try:
            await msg.delete()
        except Exception:
            pass
    context.user_data["bot_msgs"] = []

async def send_menu(update_or_message, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("📊 Estimation", callback_data="estimate")],
        [InlineKeyboardButton("# Hashtags", callback_data="hashtags")],
        [InlineKeyboardButton("✍️ Titre & Description", callback_data="annonce")],
        [InlineKeyboardButton("📖 Guide Vinted Pro", callback_data="ebook")]
    ]

    if isinstance(update_or_message, Update):
        msg = await update_or_message.message.reply_text(
            "🤖 Menu principal",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
    else:
        msg = await update_or_message.reply_text(
            "🤖 Menu principal",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    track_msg(context, msg)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await delete_all_bot_msgs(context)
    await send_menu(update, context)

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    await delete_all_bot_msgs(context)

    if query.data == "estimate":
        msg = await query.message.reply_text("📸 Envoie la photo du produit")
        track_msg(context, msg)
        return PHOTO

    if query.data == "hashtags":
        msg = await query.message.reply_text("📝 Envoie la description de ton article")
        track_msg(context, msg)
        return HASHTAGS

    if query.data == "annonce":
        msg = await query.message.reply_text(
            "📸 Envoie la photo de ton article\n\n"
            "Je vais analyser la marque, la couleur, le type de vêtement et te générer un titre + description optimisés pour Vinted ✍️"
        )
        track_msg(context, msg)
        return GENERATE_ANNONCE

    if query.data == "ebook":
        try:
            ebook_bytes = EBOOK_CONTENT.encode("utf-8")
            ebook_io = io.BytesIO(ebook_bytes)
            ebook_io.name = "Guide_Vinted_Pro.md"
            doc_msg = await query.message.reply_document(
                document=ebook_io,
                filename="Guide_Vinted_Pro.md",
                caption="📖 Voici ton Guide Vinted Pro — bonne lecture et bonnes ventes ! 💸"
            )
            track_msg(context, doc_msg)
        except Exception as e:
            logging.error(f"Erreur envoi ebook: {e}")
            err_msg = await query.message.reply_text("❌ Impossible d'envoyer le guide, réessaie.")
            track_msg(context, err_msg)
        await send_menu(query.message, context)
        return ConversationHandler.END

def get_vinted_prices(query):
    headers = {
        "User-Agent": "Mozilla/5.0",
        "Accept-Language": "fr-FR,fr;q=0.9"
    }

    prices = []

    for page in range(1, 4):
        url = f"https://www.vinted.fr/catalog?search_text={query}&page={page}"

        try:
            res = requests.get(url, headers=headers, timeout=10)
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(res.text, "html.parser")

            selectors = [
                ".price__amount",
                ".new-item-box__price",
                "[data-testid='product-price']"
            ]

            for selector in selectors:
                elements = soup.select(selector)
                for el in elements:
                    text = el.get_text().replace("€", "").replace(",", ".").strip()
                    try:
                        price = float(text)
                        if 1 < price < 1000:
                            prices.append(price)
                    except Exception:
                        pass

        except Exception:
            continue

    return prices

def fallback_estimation(query, prices):
    q = query.lower()

    if "nike" in q or "adidas" in q:
        base_min, base_avg, base_max = 10, 25, 60
    elif "hoodie" in q or "pull" in q:
        base_min, base_avg, base_max = 8, 20, 45
    elif "tshirt" in q:
        base_min, base_avg, base_max = 5, 15, 30
    elif "jean" in q:
        base_min, base_avg, base_max = 10, 30, 70
    else:
        base_min, base_avg, base_max = 5, 20, 50

    if prices and len(prices) > 3:
        prices.sort()
        clean = prices[int(len(prices) * 0.1):int(len(prices) * 0.9)]
        low = min(clean)
        avg = mean(clean)
        high = max(clean)
    else:
        low, avg, high = base_min, base_avg, base_max

    return {
        "low": round(low, 2),
        "avg": round(avg, 2),
        "high": round(high, 2)
    }

async def get_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.photo[-1].get_file()

    try:
        await update.message.delete()
    except Exception:
        pass

    msg = await update.message.reply_text("📝 Envoie la description du produit")
    track_msg(context, msg)

    return DESCRIPTION

async def get_description(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text

    try:
        await update.message.delete()
    except Exception:
        pass

    loading = await update.message.reply_text("🔎 Analyse en cours...")
    track_msg(context, loading)

    prices = get_vinted_prices(text)
    estimation = fallback_estimation(text, prices)

    result = (
        f"📊 Résultat estimation\n\n"
        f"🔎 Produit: {text}\n\n"
        f"💰 Bas: {estimation['low']}€\n"
        f"💰 Moyen: {estimation['avg']}€\n"
        f"💰 Haut: {estimation['high']}€\n\n"
        f"📈 Revente conseillée: ~{estimation['avg']}€"
    )

    await loading.edit_text(result)
    await send_menu(update.message, context)

    return ConversationHandler.END

def generate_hashtags(text):
    text_lower = text.lower()
    hashtags = set()

    brand_map = {
        "nike": ["nike", "justdoit", "swoosh"],
        "air force": ["airforce1", "af1", "nike"],
        "air max": ["airmax", "nikeairmax", "nike"],
        "jordan": ["jordan", "jumpman", "nike", "airjordan"],
        "dunk": ["nikdunk", "dunk", "nike"],
        "adidas": ["adidas", "trefoil", "3stripes"],
        "yeezy": ["yeezy", "adidas", "kanye"],
        "stan smith": ["stansmith", "adidas"],
        "ultraboost": ["ultraboost", "adidas"],
        "puma": ["puma", "catpuma"],
        "reebok": ["reebok", "classic"],
        "new balance": ["newbalance", "nb", "nb550", "nb990"],
        "lacoste": ["lacoste", "croco"],
        "ralph lauren": ["ralphlauren", "polo", "poloralph"],
        "tommy hilfiger": ["tommy", "tommyhilfiger", "tommyjeans"],
        "calvin klein": ["calvinklein", "ck"],
        "levi": ["levis", "levis501", "denim"],
        "wrangler": ["wrangler", "denim"],
        "carhartt": ["carhartt", "workwear"],
        "dickies": ["dickies", "workwear"],
        "the north face": ["thenorthface", "tnf", "northface"],
        "patagonia": ["patagonia", "outdoor"],
        "columbia": ["columbia", "outdoor"],
        "stone island": ["stoneisland"],
        "cp company": ["cpcompany"],
        "moncler": ["moncler"],
        "canada goose": ["canadagoose"],
        "supreme": ["supreme", "box", "streetwear"],
        "off white": ["offwhite", "virgil"],
        "palace": ["palace", "skate"],
        "stussy": ["stussy", "surf", "streetwear"],
        "bape": ["bape", "bathing", "ape"],
        "champion": ["champion", "reverse"],
        "fila": ["fila"],
        "kappa": ["kappa"],
        "ellesse": ["ellesse"],
        "sergio tacchini": ["sergiotacchini"],
        "gucci": ["gucci", "gg", "luxe"],
        "louis vuitton": ["louisvuitton", "lv", "luxe"],
        "balenciaga": ["balenciaga", "luxe"],
        "zara": ["zara"],
        "h&m": ["hm", "heetm"],
        "pull & bear": ["pullandbear"],
        "bershka": ["bershka"],
        "shein": ["shein"],
        "asos": ["asos"],
    }

    type_map = {
        "hoodie": ["hoodie", "sweat", "sweatshirt", "capuche"],
        "pull": ["pull", "tricot", "maille", "knit"],
        "t-shirt": ["tshirt", "tee", "teeshirt", "haut"],
        "chemise": ["chemise", "shirt", "overshirt"],
        "veste": ["veste", "jacket", "blouson"],
        "manteau": ["manteau", "coat", "pardessus"],
        "doudoune": ["doudoune", "puffer", "down"],
        "jean": ["jean", "jeans", "denim", "501"],
        "pantalon": ["pantalon", "trouser", "cargo"],
        "short": ["short", "bermuda"],
        "jogging": ["jogging", "jogger", "survêtement", "survet"],
        "robe": ["robe", "dress"],
        "jupe": ["jupe", "skirt"],
        "legging": ["legging", "collant"],
        "body": ["body", "bodysuit"],
        "crop top": ["croptop", "crop"],
        "sneakers": ["sneakers", "baskets", "chaussures", "shoes", "kicks"],
        "boots": ["boots", "bottines", "bottes"],
        "sandales": ["sandales", "claquettes"],
        "casquette": ["casquette", "cap", "snapback"],
        "bonnet": ["bonnet", "beanie"],
        "écharpe": ["echarpe", "foulard", "scarf"],
        "sac": ["sac", "bag", "backpack", "sacados"],
        "ceinture": ["ceinture", "belt"],
        "chaussettes": ["chaussettes", "socks"],
        "maillot": ["maillot", "jersey", "football", "foot"],
        "polo": ["polo"],
        "bomber": ["bomber"],
        "trench": ["trench", "imperméable"],
        "blazer": ["blazer", "costume"],
    }

    style_keywords = {
        "vintage": ["vintage", "retro", "oldschool", "90s", "80s"],
        "streetwear": ["streetwear", "street", "urban", "hype"],
        "y2k": ["y2k", "2000s", "y2kaesthetic"],
        "oversize": ["oversize", "oversized", "baggy", "loose"],
        "slim": ["slim", "skinny", "fitted"],
        "grunge": ["grunge", "rock", "punk"],
        "preppy": ["preppy", "ivy", "college"],
        "sportswear": ["sportswear", "sport", "athletic", "gym"],
        "workwear": ["workwear", "cargo", "utility"],
        "luxe": ["luxe", "luxury", "premium", "designer"],
        "casual": ["casual", "everyday", "basique"],
        "minimaliste": ["minimaliste", "minimal", "clean"],
    }

    color_keywords = {
        "noir": ["noir", "black"],
        "blanc": ["blanc", "white"],
        "gris": ["gris", "grey", "gray"],
        "bleu": ["bleu", "blue", "navy"],
        "rouge": ["rouge", "red"],
        "vert": ["vert", "green", "kaki", "khaki"],
        "beige": ["beige", "camel", "sand"],
        "marron": ["marron", "brown", "chocolate"],
        "jaune": ["jaune", "yellow"],
        "rose": ["rose", "pink"],
        "orange": ["orange"],
        "violet": ["violet", "purple"],
        "multicolor": ["multicolor", "tie-dye", "tiedye", "print"],
    }

    size_keywords = ["xs", "s ", " s,", "taille s", "size s",
                     "m ", " m,", "taille m", "size m",
                     "l ", " l,", "taille l", "size l",
                     "xl", "xxl", "xxxl", "36", "38", "40", "42", "44", "46"]

    found_brand = False
    found_type = False

    for brand, tags in brand_map.items():
        if brand in text_lower:
            found_brand = True
            hashtags.update([f"#{t}" for t in tags])

    for item_type, tags in type_map.items():
        if any(k in text_lower for k in [item_type] + tags):
            found_type = True
            hashtags.update([f"#{t}" for t in tags])

    for style, keywords in style_keywords.items():
        if any(k in text_lower for k in keywords):
            hashtags.update([f"#{k}" for k in keywords])

    for color, keywords in color_keywords.items():
        if any(k in text_lower for k in keywords):
            hashtags.add(f"#{color}")

    for size_kw in size_keywords:
        if size_kw in text_lower:
            hashtags.add("#taille" + size_kw.strip().replace("taille", "").replace("size", "").replace(",", "").strip().upper())
            break

    hashtags.update(["#vinted", "#vinted_fr", "#secondmain", "#occasion", "#mode"])

    if found_brand or found_type:
        hashtags.update(["#streetwear", "#fashion", "#ootd", "#style"])

    if not found_type and not found_brand:
        hashtags.update(["#vintage", "#tendance", "#shopping", "#bonplan", "#fripes"])

    return sorted(hashtags)[:35]

async def get_hashtags(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text

    try:
        await update.message.delete()
    except Exception:
        pass

    tags = generate_hashtags(text)
    result = "🔥 Hashtags optimisés :\n\n" + " ".join(tags)

    msg = await update.message.reply_text(result)
    track_msg(context, msg)

    await send_menu(update.message, context)

    return ConversationHandler.END

async def generate_annonce_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        await update.message.delete()
    except Exception:
        pass

    loading = await update.message.reply_text("🔍 Analyse en cours, j'examine ta photo...")
    track_msg(context, loading)

    try:
        photo_file = await update.message.photo[-1].get_file()
        photo_bytes = await photo_file.download_as_bytearray()

        await loading.edit_text("✍️ Génération du titre et de la description...")

        image = PIL.Image.open(io.BytesIO(bytes(photo_bytes)))

        prompt = (
            "Tu es un expert en vente sur Vinted. "
            "À partir de cette photo de vêtement ou d'article de mode, analyse l'image et génère "
            "une annonce Vinted optimisée en français. "
            "Détecte : la marque (si visible), le type d'article, la couleur dominante, "
            "le style (vintage, streetwear, sport, classique…), et tout détail pertinent. "
            "Format de réponse STRICT :\n"
            "TITRE: [titre accrocheur max 60 caractères]\n"
            "DESCRIPTION: [description vendeuse 3-5 lignes, mentionne marque, couleur, style, état supposé, "
            "conseil de taille si possible]\n"
            "MARQUE: [nom de la marque ou 'Non identifiée']\n"
            "COULEUR: [couleur(s) principale(s)]\n"
            "CATÉGORIE: [type d'article ex: Hoodie, Jean, Sneakers…]"
        )

        response = gemini_model.generate_content([prompt, image])
        content = response.text.strip()

        lines = {}
        for line in content.split("\n"):
            if ":" in line:
                key, _, val = line.partition(":")
                lines[key.strip().upper()] = val.strip()

        titre = lines.get("TITRE", "")
        description = lines.get("DESCRIPTION", "")
        marque = lines.get("MARQUE", "Non identifiée")
        couleur = lines.get("COULEUR", "")
        categorie = lines.get("CATÉGORIE", lines.get("CATEGORIE", ""))

        if not titre:
            titre = content.split("\n")[0][:60]
        if not description:
            description = content

        result = (
            "✍️ Annonce générée pour Vinted\n"
            "────────────────────────\n\n"
            f"🏷️ Titre :\n{titre}\n\n"
            f"📝 Description :\n{description}\n\n"
            "────────────────────────\n"
            f"🔖 Marque : {marque}\n"
            f"🎨 Couleur : {couleur}\n"
            f"👗 Catégorie : {categorie}\n\n"
            "💡 Copie le titre et la description directement dans ton annonce Vinted !"
        )

        try:
            await loading.delete()
        except Exception:
            pass
        context.user_data["bot_msgs"] = [
            m for m in context.user_data.get("bot_msgs", [])
            if m.message_id != loading.message_id
        ]

        result_msg = await update.message.reply_text(result)
        track_msg(context, result_msg)

    except Exception as e:
        logging.error(f"Erreur génération annonce: {e}")
        await loading.edit_text(
            "❌ Une erreur s'est produite lors de l'analyse. "
            "Assure-toi que ta clé GEMINI_API_KEY est bien configurée et réessaie."
        )

    await send_menu(update.message, context)
    return ConversationHandler.END

flask_app = Flask(__name__)

@flask_app.route("/")
def index():
    return """<!DOCTYPE html>
<html lang="fr">
<head><meta charset="UTF-8"><title>Bot Telegram Vinted</title>
<style>
  body { margin:0; min-height:100vh; display:flex; align-items:center; justify-content:center;
         background:linear-gradient(135deg,#1a1a2e,#16213e,#0f3460); font-family:'Segoe UI',sans-serif; color:#fff; }
  .card { text-align:center; padding:2.5rem; max-width:480px; }
  .icon { font-size:72px; margin-bottom:1rem; }
  h1 { font-size:28px; margin-bottom:.5rem; }
  p { opacity:.7; font-size:15px; margin-bottom:2rem; }
  .features { background:rgba(255,255,255,.08); border-radius:14px; padding:1.5rem; text-align:left; margin-bottom:1.5rem; }
  .feat { display:flex; gap:12px; margin-bottom:12px; align-items:flex-start; }
  .feat-icon { font-size:20px; }
  .feat-title { font-weight:600; font-size:14px; }
  .feat-desc { font-size:13px; opacity:.6; }
  .status { background:rgba(0,200,150,.15); border:1px solid rgba(0,200,150,.3); border-radius:10px;
             padding:.8rem 1.2rem; display:inline-flex; align-items:center; gap:8px; }
  .dot { width:10px; height:10px; background:#00c896; border-radius:50%; box-shadow:0 0 8px #00c896; animation: pulse 2s infinite; }
  @keyframes pulse { 0%,100%{opacity:1} 50%{opacity:.4} }
  .feat-title { font-weight:600; font-size:14px; }
  .hint { margin-top:1.5rem; font-size:13px; opacity:.5; }
</style></head>
<body><div class="card">
  <div class="icon">🤖</div>
  <h1>Bot Telegram Vinted</h1>
  <p>Ton assistant intelligent pour vendre sur Vinted</p>
  <div class="features">
    <div class="feat"><span class="feat-icon">📊</span><div><div class="feat-title">Estimation de prix</div><div class="feat-desc">Analyse les prix Vinted en temps réel</div></div></div>
    <div class="feat"><span class="feat-icon">#</span><div><div class="feat-title">Génération de hashtags</div><div class="feat-desc">Hashtags optimisés pour ta niche</div></div></div>
    <div class="feat"><span class="feat-icon">✍️</span><div><div class="feat-title">Titre &amp; Description IA</div><div class="feat-desc">Envoie une photo → titre + description générés automatiquement</div></div></div>
    <div class="feat"><span class="feat-icon">✨</span><div><div class="feat-title">Amélioration photo</div><div class="feat-desc">Fond blanc professionnel via IA</div></div></div>
    <div class="feat"><span class="feat-icon">📖</span><div><div class="feat-title">Guide Vinted Pro</div><div class="feat-desc">Stratégie complète d'achat / revente</div></div></div>
  </div>
  <div class="status"><span class="dot"></span><span style="color:#00c896;font-weight:600;font-size:14px">Bot en ligne et actif</span></div>
  <p class="hint">Ouvre Telegram et envoie <strong>/start</strong> à ton bot pour commencer</p>
</div></body></html>"""

@flask_app.route("/healthz")
def healthz():
    return {"status": "ok"}, 200

def build_conversation(ptb_app):
    conv = ConversationHandler(
        entry_points=[
            CommandHandler("start", start),
            CallbackQueryHandler(button_handler)
        ],
        states={
            PHOTO: [MessageHandler(filters.PHOTO, get_photo)],
            DESCRIPTION: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_description)],
            HASHTAGS: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_hashtags)],
            GENERATE_ANNONCE: [MessageHandler(filters.PHOTO, generate_annonce_photo)]
        },
        fallbacks=[CommandHandler("start", start)]
    )
    ptb_app.add_handler(conv)

def main():
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    if not token:
        raise ValueError("TELEGRAM_BOT_TOKEN non défini dans les variables d'environnement")

    webhook_url = os.environ.get("WEBHOOK_URL", "").rstrip("/")
    port = int(os.environ.get("PORT", 5000))

    ptb_app = ApplicationBuilder().token(token).build()
    build_conversation(ptb_app)

    if webhook_url:
        # ── MODE WEBHOOK (production sur Render) ──────────────────────────
        loop = asyncio.new_event_loop()

        async def startup():
            await ptb_app.initialize()
            await ptb_app.start()
            target = f"{webhook_url}/webhook/{token}"
            await ptb_app.bot.set_webhook(target)
            print(f"✅ Webhook enregistré : {target}")

        def run_loop():
            asyncio.set_event_loop(loop)
            loop.run_until_complete(startup())
            loop.run_forever()

        threading.Thread(target=run_loop, daemon=True).start()

        @flask_app.route(f"/webhook/{token}", methods=["POST"])
        def webhook():
            data = flask_request.get_json(force=True)
            update = Update.de_json(data, ptb_app.bot)
            future = asyncio.run_coroutine_threadsafe(
                ptb_app.process_update(update), loop
            )
            try:
                future.result(timeout=30)
            except Exception as e:
                logging.error(f"Erreur traitement update: {e}")
            return "ok", 200

        print(f"🌐 Mode webhook — port {port}")
        flask_app.run(host="0.0.0.0", port=port, use_reloader=False)

    else:
        # ── MODE POLLING (développement sur Replit) ───────────────────────
        threading.Thread(
            target=lambda: flask_app.run(
                host="0.0.0.0", port=port, use_reloader=False
            ),
            daemon=True
        ).start()
        print(f"🌐 Mode polling — serveur web démarré sur le port {port}")
        print("🤖 Bot lancé en mode polling...")
        ptb_app.run_polling()

if __name__ == "__main__":
    main()
