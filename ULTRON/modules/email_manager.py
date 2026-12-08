"""
ULTRON Email Manager
====================
Email senden und empfangen via Gmail/IMAP
"""

import os
import json
import smtplib
import imaplib
import email
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from datetime import datetime
from typing import List, Dict, Optional

class EmailManager:
    """Email Management für ULTRON"""
    
    def __init__(self, config_path: str = "config.json"):
        self.config = self._load_config(config_path)
        self.smtp_server = None
        self.imap_server = None
        
        # Email-Konfiguration
        self.email_address = os.getenv("EMAIL_ADDRESS") or self.config.get("email", {}).get("address", "")
        self.email_password = os.getenv("EMAIL_PASSWORD") or self.config.get("email", {}).get("password", "")
        self.smtp_host = self.config.get("email", {}).get("smtp_host", "smtp.gmail.com")
        self.smtp_port = self.config.get("email", {}).get("smtp_port", 587)
        self.imap_host = self.config.get("email", {}).get("imap_host", "imap.gmail.com")
        self.imap_port = self.config.get("email", {}).get("imap_port", 993)
        
        # Kontakte
        self.contacts_file = "data/contacts.json"
        self.contacts = self._load_contacts()
        
    def _load_config(self, path: str) -> dict:
        """Lädt Konfiguration"""
        try:
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {}
    
    def _load_contacts(self) -> dict:
        """Lädt Kontakte"""
        try:
            os.makedirs("data", exist_ok=True)
            with open(self.contacts_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {}
    
    def _save_contacts(self):
        """Speichert Kontakte"""
        os.makedirs("data", exist_ok=True)
        with open(self.contacts_file, 'w', encoding='utf-8') as f:
            json.dump(self.contacts, f, indent=2, ensure_ascii=False)
    
    def add_contact(self, name: str, email: str, phone: str = "", notes: str = "") -> str:
        """Fügt neuen Kontakt hinzu"""
        self.contacts[name.lower()] = {
            "name": name,
            "email": email,
            "phone": phone,
            "notes": notes,
            "added": datetime.now().isoformat()
        }
        self._save_contacts()
        return f"Kontakt {name} wurde hinzugefügt"
    
    def get_contact(self, name: str) -> Optional[dict]:
        """Findet Kontakt nach Name"""
        # Exakte Suche
        if name.lower() in self.contacts:
            return self.contacts[name.lower()]
        
        # Teilsuche
        for key, contact in self.contacts.items():
            if name.lower() in key or name.lower() in contact.get("name", "").lower():
                return contact
        
        return None
    
    def list_contacts(self) -> List[dict]:
        """Listet alle Kontakte"""
        return list(self.contacts.values())
    
    def connect_smtp(self) -> bool:
        """Verbindet mit SMTP Server"""
        if not self.email_address or not self.email_password:
            print("⚠️ Email nicht konfiguriert")
            return False
        
        try:
            self.smtp_server = smtplib.SMTP(self.smtp_host, self.smtp_port)
            self.smtp_server.starttls()
            self.smtp_server.login(self.email_address, self.email_password)
            return True
        except Exception as e:
            print(f"❌ SMTP Verbindung fehlgeschlagen: {e}")
            return False
    
    def connect_imap(self) -> bool:
        """Verbindet mit IMAP Server"""
        if not self.email_address or not self.email_password:
            print("⚠️ Email nicht konfiguriert")
            return False
        
        try:
            self.imap_server = imaplib.IMAP4_SSL(self.imap_host, self.imap_port)
            self.imap_server.login(self.email_address, self.email_password)
            return True
        except Exception as e:
            print(f"❌ IMAP Verbindung fehlgeschlagen: {e}")
            return False
    
    def send_email(self, to: str, subject: str, body: str, 
                   attachments: List[str] = None, html: bool = False) -> str:
        """
        Sendet eine Email
        
        Args:
            to: Empfänger (Email oder Kontaktname)
            subject: Betreff
            body: Nachrichtentext
            attachments: Liste von Dateipfaden
            html: Ob Body HTML ist
        """
        # Kontakt auflösen
        contact = self.get_contact(to)
        if contact:
            to_address = contact["email"]
            to_name = contact["name"]
        else:
            to_address = to
            to_name = to
        
        if not self.connect_smtp():
            return "❌ Konnte nicht mit Email-Server verbinden"
        
        try:
            msg = MIMEMultipart()
            msg['From'] = self.email_address
            msg['To'] = to_address
            msg['Subject'] = subject
            
            # Body
            if html:
                msg.attach(MIMEText(body, 'html'))
            else:
                msg.attach(MIMEText(body, 'plain'))
            
            # Anhänge
            if attachments:
                for file_path in attachments:
                    if os.path.exists(file_path):
                        with open(file_path, 'rb') as f:
                            part = MIMEBase('application', 'octet-stream')
                            part.set_payload(f.read())
                            encoders.encode_base64(part)
                            part.add_header(
                                'Content-Disposition',
                                f'attachment; filename={os.path.basename(file_path)}'
                            )
                            msg.attach(part)
            
            # Senden
            self.smtp_server.sendmail(self.email_address, to_address, msg.as_string())
            self.smtp_server.quit()
            
            return f"✅ Email an {to_name} ({to_address}) gesendet"
            
        except Exception as e:
            return f"❌ Fehler beim Senden: {e}"
    
    def get_unread_emails(self, limit: int = 10) -> List[dict]:
        """Holt ungelesene Emails"""
        if not self.connect_imap():
            return []
        
        try:
            self.imap_server.select('INBOX')
            _, message_numbers = self.imap_server.search(None, 'UNSEEN')
            
            emails = []
            for num in message_numbers[0].split()[-limit:]:
                _, msg_data = self.imap_server.fetch(num, '(RFC822)')
                email_body = msg_data[0][1]
                msg = email.message_from_bytes(email_body)
                
                # Decode subject
                subject = msg['subject']
                if subject:
                    decoded = email.header.decode_header(subject)[0]
                    if isinstance(decoded[0], bytes):
                        subject = decoded[0].decode(decoded[1] or 'utf-8')
                    else:
                        subject = decoded[0]
                
                # Get body
                body = ""
                if msg.is_multipart():
                    for part in msg.walk():
                        if part.get_content_type() == "text/plain":
                            body = part.get_payload(decode=True).decode('utf-8', errors='ignore')
                            break
                else:
                    body = msg.get_payload(decode=True).decode('utf-8', errors='ignore')
                
                emails.append({
                    "id": num.decode(),
                    "from": msg['from'],
                    "subject": subject,
                    "date": msg['date'],
                    "body": body[:500] + "..." if len(body) > 500 else body
                })
            
            self.imap_server.logout()
            return emails
            
        except Exception as e:
            print(f"❌ Fehler beim Abrufen: {e}")
            return []
    
    def get_recent_emails(self, limit: int = 10, folder: str = "INBOX") -> List[dict]:
        """Holt die neuesten Emails"""
        if not self.connect_imap():
            return []
        
        try:
            self.imap_server.select(folder)
            _, message_numbers = self.imap_server.search(None, 'ALL')
            
            emails = []
            nums = message_numbers[0].split()[-limit:]
            
            for num in reversed(nums):  # Neueste zuerst
                _, msg_data = self.imap_server.fetch(num, '(RFC822)')
                email_body = msg_data[0][1]
                msg = email.message_from_bytes(email_body)
                
                # Decode subject
                subject = msg['subject']
                if subject:
                    decoded = email.header.decode_header(subject)[0]
                    if isinstance(decoded[0], bytes):
                        subject = decoded[0].decode(decoded[1] or 'utf-8')
                    else:
                        subject = decoded[0]
                
                emails.append({
                    "id": num.decode(),
                    "from": msg['from'],
                    "subject": subject,
                    "date": msg['date'],
                    "read": True  # In diesem Kontext bereits abgerufen
                })
            
            self.imap_server.logout()
            return emails
            
        except Exception as e:
            print(f"❌ Fehler: {e}")
            return []
    
    def search_emails(self, query: str, limit: int = 10) -> List[dict]:
        """Sucht Emails nach Betreff oder Absender"""
        if not self.connect_imap():
            return []
        
        try:
            self.imap_server.select('INBOX')
            
            # Suche nach Betreff
            _, subject_nums = self.imap_server.search(None, f'SUBJECT "{query}"')
            # Suche nach Absender
            _, from_nums = self.imap_server.search(None, f'FROM "{query}"')
            
            # Kombiniere Ergebnisse
            all_nums = set(subject_nums[0].split() + from_nums[0].split())
            
            emails = []
            for num in list(all_nums)[-limit:]:
                _, msg_data = self.imap_server.fetch(num, '(RFC822)')
                email_body = msg_data[0][1]
                msg = email.message_from_bytes(email_body)
                
                subject = msg['subject']
                if subject:
                    decoded = email.header.decode_header(subject)[0]
                    if isinstance(decoded[0], bytes):
                        subject = decoded[0].decode(decoded[1] or 'utf-8')
                    else:
                        subject = decoded[0]
                
                emails.append({
                    "id": num.decode(),
                    "from": msg['from'],
                    "subject": subject,
                    "date": msg['date']
                })
            
            self.imap_server.logout()
            return emails
            
        except Exception as e:
            print(f"❌ Suche fehlgeschlagen: {e}")
            return []
    
    def reply_to_email(self, email_id: str, body: str) -> str:
        """Antwortet auf eine Email"""
        if not self.connect_imap():
            return "❌ Konnte nicht verbinden"
        
        try:
            self.imap_server.select('INBOX')
            _, msg_data = self.imap_server.fetch(email_id.encode(), '(RFC822)')
            email_body = msg_data[0][1]
            original = email.message_from_bytes(email_body)
            
            # Original-Infos
            to = original['from']
            subject = original['subject']
            if not subject.lower().startswith('re:'):
                subject = f"Re: {subject}"
            
            self.imap_server.logout()
            
            # Sende Antwort
            return self.send_email(to, subject, body)
            
        except Exception as e:
            return f"❌ Antwort fehlgeschlagen: {e}"
    
    def create_draft(self, to: str, subject: str, body: str) -> str:
        """Erstellt einen Email-Entwurf"""
        # Kontakt auflösen
        contact = self.get_contact(to)
        if contact:
            to_address = contact["email"]
        else:
            to_address = to
        
        draft = {
            "to": to_address,
            "subject": subject,
            "body": body,
            "created": datetime.now().isoformat()
        }
        
        # Speichere Entwurf lokal
        drafts_file = "data/email_drafts.json"
        try:
            with open(drafts_file, 'r') as f:
                drafts = json.load(f)
        except:
            drafts = []
        
        drafts.append(draft)
        
        os.makedirs("data", exist_ok=True)
        with open(drafts_file, 'w') as f:
            json.dump(drafts, f, indent=2)
        
        return f"✅ Entwurf gespeichert: '{subject}'"
    
    def summarize_inbox(self) -> str:
        """Erstellt eine Zusammenfassung des Posteingangs"""
        unread = self.get_unread_emails(20)
        recent = self.get_recent_emails(10)
        
        summary = f"""
📬 POSTEINGANG ZUSAMMENFASSUNG
{'='*40}

📩 Ungelesene Nachrichten: {len(unread)}
"""
        
        if unread:
            summary += "\n🔴 UNGELESEN:\n"
            for mail in unread[:5]:
                summary += f"  • {mail['from'][:30]}: {mail['subject'][:40]}\n"
        
        summary += f"\n📋 NEUESTE EMAILS:\n"
        for mail in recent[:5]:
            summary += f"  • {mail['from'][:30]}: {mail['subject'][:40]}\n"
        
        return summary


# Globale Instanz
_email_manager = None

def get_email_manager() -> EmailManager:
    """Gibt Email Manager Instanz zurück"""
    global _email_manager
    if _email_manager is None:
        _email_manager = EmailManager()
    return _email_manager


# Convenience Funktionen
def send_email(to: str, subject: str, body: str) -> str:
    return get_email_manager().send_email(to, subject, body)

def check_emails() -> str:
    emails = get_email_manager().get_unread_emails(5)
    if not emails:
        return "Keine neuen Emails"
    
    result = f"Du hast {len(emails)} ungelesene Emails:\n"
    for mail in emails:
        result += f"• Von {mail['from']}: {mail['subject']}\n"
    return result

def add_contact(name: str, email: str) -> str:
    return get_email_manager().add_contact(name, email)

def inbox_summary() -> str:
    return get_email_manager().summarize_inbox()
