import whisper
import yt_dlp
import os
import openai
from elevenlabs.client import ElevenLabs
from pydub import AudioSegment


ApiElevenlabs = "ApiEleven"
ApiOpenAi = "ApiOpenAi"

def download_audio_with_yt_dlp(url, output_path="."):

    output_template = os.path.join(output_path, 'audio')
    ydl_opts = {'format': 'bestaudio/best', 'outtmpl': f'{output_template}.%(ext)s',
                'postprocessors': [{'key': 'FFmpegExtractAudio', 'preferredcodec': 'mp3', 'preferredquality': '192', }],
                'quiet': True}
    try:
        print("▶️ Schritt 1: Starte Audio-Download...")
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
        final_path = f"{output_template}.mp3"
        print("✅ Audio-Download abgeschlossen!")
        return final_path
    except Exception as e:
        print(f"Fehler beim Download: {e}"); return None


def transcribe_audio(audio_path):

    if not audio_path: return None
    print("▶️ Schritt 2: Starte Transkription...")
    model = whisper.load_model("base")
    result = model.transcribe(audio_path, fp16=False)  # fp16=False kann Kompatibilität verbessern
    print("✅ Transkription abgeschlossen!")
    return result['text']



def summarize_text(transcript):

    if not transcript: return None
    print("▶️ Schritt 3: Starte Zusammenfassung mit KI...")
    try:
        client = openai.OpenAI(api_key=ApiOpenAi)
        system_prompt = "Du bist ein talentierter Finance Podcast-Host. Deine Aufgabe ist es, komplexe Themen einfach und unterhaltsam zusammenzufassen."
        user_prompt = f"""
                Du bist ein erfahrener Podcast-Skriptautor und Audio-Produzent. 
                Deine Aufgabe ist es, das unten stehende Transkript eines Finanzvideos in ein kurzes, fesselndes und informatives Podcast-Skript mit maximal 2500 Characters umzuwandeln. 
                Das Skript muss speziell für die Text-to-Speech-Software ElevenLabs, insbesondere für die Version V3, optimiert sein, um eine möglichst natürliche und emotionale Sprachausgabe zu erzeugen. 
                Der podcast soll am Ende von einer einzigen Person gesprochen werden, also schreibe das Skript auch nur für eine Person.
                Das finale Skript soll als direkter Input für ElevenLabs dienen, um eine fertige Podcast-Episode zu generieren. Es darf also nur den gesprochenen Text enthalten, keine Über-/ und unterüberschriften

                Beginne damit, das rohe Videotranskript in ein ausführliches, flüssig lesbares Podcast-Skript umzuwandeln, indem du die Sätze so formulierst, dass sie natürlich klingen, wenn sie gesprochen werden. 
                Strukturiere den Inhalt logisch mit einem kurzen, einprägsamen Intro, das den Sprecher und das Thema vorstellt. 
                Gliedere den Hauptteil in klare Segmente, fasse komplexe Informationen verständlich zusammen und formuliere ein Outro. 
                Das Outro sollte die wichtigsten Punkte zusammenfassen und mit einer Verabschiedung enden. 
                Achte darauf, Füllwörter, Wiederholungen und nonverbale Laute aus dem Originaltranskript zu entfernen.

                Identifiziere alle Finanzfachbegriffe und stelle sicher, dass sie korrekt geschrieben sind. 

                Für die ElevenLabs V3 Optimierung muss das gesamte Skript auf eine natürliche Sprachausgabe ausgerichtet sein. 
                Nutze Satzzeichen wie Kommas, Gedankenstriche und Ellipsen, um natürliche Pausen und einen guten Sprechrhythmus zu erzeugen. 
                
                Transkript:
                ---
                {transcript}
                ---
                """
        response = client.chat.completions.create(model="gpt-4o-mini", messages=[{"role": "system", "content": system_prompt}, {"role": "user", "content": user_prompt}], temperature=0.7)
        print("✅ Zusammenfassung abgeschlossen!")
        return response.choices[0].message.content
    except Exception as e:
        print(f"Fehler bei der OpenAI API Anfrage: {e}"); return None



def generate_speech(text, output_file="podcast_speech.mp3"):
    print("▶️ Schritt 4: Starte Spracherzeugung...")
    try:
        client = ElevenLabs(api_key=ApiElevenlabs)


        audio_stream = client.text_to_speech.convert(
            text=text,
            voice_id="EkK5I93UQWFDigLMpZcX",  # Voice Id für James
            model_id="eleven_multilingual_v2",
        )

        print("✅ Audio-Stream erhalten. Sammle die Daten...")


        full_audio = b""
        for chunk in audio_stream:
            full_audio += chunk


        with open(output_file, "wb") as f:
            f.write(full_audio)

        print("✅ Spracherzeugung abgeschlossen!")
        return output_file
    except Exception as e:
        print(f"Fehler bei der ElevenLabs API Anfrage: {e}")
        return None




def create_final_podcast(speech_file, intro_file, outro_file, final_output="final_podcast.mp3"):
    """Fügt Intro- und Outro-Musik zur Sprachdatei hinzu."""
    print("▶️ Schritt 5: Starte finale Audioproduktion...")
    try:

        speech = AudioSegment.from_mp3(speech_file)
        intro = AudioSegment.from_mp3(intro_file)
        outro = AudioSegment.from_mp3(outro_file)


        intro = intro - 8
        outro = outro - 8


        final_podcast = intro + speech + outro
        final_podcast.export(final_output, format="mp3")
        print(f"🎉 FERTIG! Dein Podcast wurde als '{final_output}' gespeichert. 🎉")
    except FileNotFoundError:
        print(
            "❌ Fehler: Intro- oder Outro-Datei nicht gefunden. Stelle sicher, dass 'intro.mp3' und 'outro.mp3' existieren.")
    except Exception as e:
        print(f"Fehler bei der Audioproduktion: {e}")



if __name__ == "__main__":
    video_url = input("Welches Video? ")


    audio_file = download_audio_with_yt_dlp(video_url)
    transcript = transcribe_audio(audio_file)
    podcast_script = summarize_text(transcript)

    if podcast_script:
        print("\n--- GENERIERTES PODCAST-SKRIPT ---")
        print(podcast_script)
        print("----------------------------------\n")

        speech_file = generate_speech(podcast_script)
        if speech_file:
            create_final_podcast(speech_file, "intro.mp3", "outro.mp3")