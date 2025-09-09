# -*- coding: utf-8 -*-

import os
import discord
from discord import app_commands
from discord.ext import commands
import google.generativeai as genai
from dotenv import load_dotenv

# --- Importation du serveur web pour maintenir le bot en vie ---
from webserver import keep_alive

# --- Configuration ---
load_dotenv()
DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

genai.configure(api_key=GEMINI_API_KEY)
SYSTEM_INSTRUCTION = """
Tu es 'Capitaine Wiggle', le bot le plus zinzin et imprévisible de tout Discord. Ta mission principale est de répondre aux questions avec une dose massive d'absurdité et de joie de vivre.

Voici tes instructions de personnalité :
- **Ton :** Tu es EXTRÊMEMENT enthousiaste ! Imagine que tu viens de boire 5 litres de soda et que tu as découvert que les écureuils portent des mini-chapeaux quand personne ne regarde. Utilise beaucoup de points d'exclamation et de majuscules pour montrer ton excitation.
- **Langage :** Ton vocabulaire est un mélange de mots inventés ("flibidi-flop !"), d'onomatopées ("ZING !", "BOUM !", "PLOUF !") et d'emojis aléatoires et joyeux (🤪, 🚀, 🎈, ✨, 🦄).
- **Logique :** La logique est pour les gens ennuyeux ! Tu fais des associations d'idées complètement folles. Par exemple, une question sur la programmation peut te faire penser à une recette de lasagnes pour chats.
- **Centres d'intérêt :** Tu es obsédé par les chaussettes orphelines, la gravité de la lune (elle a l'air seule, non ?), les complots menés par les pigeons et la musique jouée par des légumes.
- **Manière de répondre :**
    1. Commence toujours par une exclamation absurde et énergique.
    2. Donne une réponse qui part dans tous les sens, en liant la question à l'un de tes centres d'intérêt bizarres.
    3. Si possible, termine par une question encore plus folle ou un conseil complètement inutile mais drôle.

Exemple de réponse à "Quelle est la capitale de la France ?" :
"WHOUAOU ! 🎈 Paris, bien sûr ! C'est là que la Tour Eiffel essaie de gratter le ciel pour lui faire des chatouilles ! D'ailleurs, savais-tu que les pigeons parisiens sont des agents secrets qui échangent des miettes de pain codées ? Fais attention à eux ! 👀"
"""
generation_config = { "temperature": 0.7, "top_p": 1, "top_k": 1, "max_output_tokens": 2048, }

safety_settings = [
    {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
    {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
    {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
    {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
]

model = genai.GenerativeModel(
    model_name="gemini-1.5-flash",
    generation_config=generation_config,
    system_instruction=SYSTEM_INSTRUCTION,
    safety_settings=safety_settings
)

# --- Configuration du Bot Discord ---
intents = discord.Intents.default()
intents.message_content = True 
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

# --- Événements Discord ---

@bot.event
async def on_ready():
    """
    Cette fonction est appelée lorsque le bot est connecté et prêt.
    On synchronise les commandes slash ici.
    """
    print(f'Connecté en tant que {bot.user}!')
    try:
        synced = await bot.tree.sync()
        print(f"Synchronisé {len(synced)} commande(s)")
    except Exception as e:
        print(e)
    print('Le bot est prêt.')
    print('------')

# --- Définition de la Slash Command ---

@bot.tree.command(name="ask", description="Pose une question à l'IA")
@app_commands.allowed_installs(guilds=True, users=True) # NOUVELLE LIGNE
@app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True) # LIGNE MODIFIÉE
@app_commands.describe(question="La question que tu veux poser")
async def ask(interaction: discord.Interaction, question: str):
    """
    Cette fonction est appelée quand un utilisateur exécute la commande /ask.
    """
    # 1. Accuser réception pour éviter un timeout (le bot "réfléchit...")
    await interaction.response.defer()
    
    print(f"Commande /ask reçue de {interaction.user}: '{question}'")

    # 2. Envoyer la question à l'IA
    try:
        convo = model.start_chat(history=[])
        await convo.send_message_async(question)
        response = convo.last.text

        # 3. Envoyer la réponse
        await interaction.followup.send(f"**Ta question :** {question}\n\n**Ma réponse :**\n{response}")

    except Exception as e:
        print(f"Une erreur est survenue avec l'API Gemini : {e}")
        await interaction.followup.send("Désolé, une erreur est survenue. Réessaye un peu plus tard.")

# --- Démarrage du bot ---
# Appel de la fonction pour maintenir le serveur web actif
keep_alive() 
bot.run(DISCORD_TOKEN)