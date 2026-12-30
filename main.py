"""Berger AI — terminalden çalışan ilk sürüm."""
from dotenv import load_dotenv
from ai_brain import AIBrain


def main() -> None:
    load_dotenv()
    print("=" * 48)
    print("BERGER AI | İlk sürüm")
    print("Çıkmak için: çıkış")
    print("=" * 48)
    try:
        brain = AIBrain()
    except Exception as exc:
        print(f"Kurulum hatası: {exc}")
        return

    while True:
        try:
            message = input("\nSen: ").strip()
            if message.lower() in {"çıkış", "exit", "quit"}:
                print("Berger: Görüşürüz!")
                break
            if not message:
                continue
            print("\nBerger:", brain.reply(message))
        except KeyboardInterrupt:
            print("\nBerger: Görüşürüz!")
            break
        except Exception as exc:
            print(f"\nBir hata oluştu: {exc}")

if __name__ == "__main__":
    main()
