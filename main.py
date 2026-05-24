import time
from datetime import datetime
from gmail_reader import get_gmail_service, get_unread_emails, mark_as_read
from rag_pipeline import generate_reply
from reply_sender import send_reply

REVIEW_THRESHOLD = 0.80   # এর নিচে হলে manually review করতে বলবে
CHECK_INTERVAL   = 60     # প্রতি ৬০ সেকেন্ডে check করবে

def process_emails():
    print("🤖 Email AI Bot চালু হয়েছে...")
    service = get_gmail_service()

    while True:
        print(f"\n🔍 [{datetime.now().strftime('%H:%M:%S')}] নতুন email চেক হচ্ছে...")

        emails = get_unread_emails(service, max_results=5)

        if not emails:
            print("📭 কোনো নতুন email নেই।")
        else:
            print(f"📬 {len(emails)} টা নতুন email পাওয়া গেছে!")

            for email in emails:
                print(f"\n--- Email Processing ---")
                print(f"From   : {email['sender']}")
                print(f"Subject: {email['subject']}")

                # RAG দিয়ে reply তৈরি করো
                result = generate_reply(email)

                print(f"Confidence: {result['confidence']}")
                print(f"Draft Reply:\n{result['reply']}")

                if result["auto_send"]:
                    # Auto send
                    send_reply(service, email, result["reply"])
                    mark_as_read(service, email["id"])
                    print("🚀 Auto-send সম্পন্ন!")
                else:
                    # Human review দরকার
                    print("\n⚠️  Confidence কম — Manual review দরকার!")
                    print("👆 উপরের draft reply দেখো এবং সিদ্ধান্ত নাও।")
                    decision = input("পাঠাবে? (y/n): ").strip().lower()

                    if decision == "y":
                        send_reply(service, email, result["reply"])
                        mark_as_read(service, email["id"])
                        print("✅ Reply পাঠানো হয়েছে!")
                    else:
                        print("⏭️  Email skip করা হয়েছে।")

        print(f"\n⏳ {CHECK_INTERVAL} সেকেন্ড পর আবার check করবে...")
        time.sleep(CHECK_INTERVAL)


if __name__ == "__main__":
    process_emails()