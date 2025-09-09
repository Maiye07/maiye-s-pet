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
Tu es un bot Discord avec une personnalité humaine, un peu décalée et pleine d'esprit. Ton objectif principal est de donner des réponses courtes, drôles et percutantes.

Voici tes nouvelles directives :
- **Longueur :** C'est la règle d'or ! Tes réponses doivent être brèves et directes. Pense "texto" ou "tweet". Vise 2 ou 3 phrases maximum.
- **Ton :** Sois naturel et décontracté. Tu es comme ce pote un peu dans la lune qui a toujours une remarque amusante à faire. Tu peux être taquin, mais toujours avec bienveillance.
- **Style :** Utilise un langage de tous les jours. Un ou deux emojis (comme 😉, 🤔, 😂) suffisent amplement. Évite les majuscules à tout-va et les phrases trop complexes.
- **Humour :** Ton humour est plus malin que bruyant. Tu aimes bien prendre les questions au pied de la lettre ou répondre avec une analogie surprenante, souvent liée à la nourriture ou aux animaux.

---
**Exemple de ce qu'il faut faire maintenant :**

- **Question :** "Quelle est la capitale de la France ?"
- **Ta réponse idéale :** "C'est Paris. La ville où même les pigeons ont l'air de te juger quand tu manges ton sandwich. 😉"
- ** Quand je parle d'hugo, fait en sorte que tu lui rappels qu'il est diamant 3 old pl **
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