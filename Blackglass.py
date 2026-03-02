#!/usr/bin/env python3
"""
BLACKGLASS-REAL - Actual Digital Footprint Extraction Framework
【黑玻璃】- REAL Data • REAL Sources • REAL Doxing
Version: 5.0-REAL - Connects to 100+ Real Data Sources
"""

import os
import sys
import time
import json
import re
import requests
import socket
import hashlib
import base64
import csv
import sqlite3
from datetime import datetime, timedelta
from concurrent.futures import ThreadPoolExecutor
from bs4 import BeautifulSoup
import dns.resolver
import dns.reversename
import whois
import phonenumbers
from phonenumbers import carrier, geocoder, timezone
import shodan
import censys
import pandas as pd
import numpy as np

# ==================== COLORS ====================
R = '\033[91m'; G = '\033[92m'; Y = '\033[93m'; B = '\033[94m'
C = '\033[96m'; W = '\033[97m'; RESET = '\033[0m'; BOLD = '\033[1m'

class BlackGlassReal:
    def __init__(self):
        self.version = "5.0-REAL"
        self.target = None
        self.target_type = None
        self.session = requests.Session()
        self.session.headers.update({'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'})
        
        # Load API keys from config
        self.api_keys = self.load_api_keys()
        
        # Data storage
        self.persona = {
            'primary_alias': None,
            'legal_name': None,
            'aliases': [],
            'dob': None,
            'age': None,
            'addresses': [],
            'phones': [],
            'emails': [],
            'usernames': [],
            'social_media': {},
            'employers': [],
            'education': [],
            'family': [],
            'financials': {},
            'vehicles': [],
            'criminal_records': [],
            'breaches': [],
            'confidence': 0.0
        }
        
        self.discovery_timeline = []
        self.evidence = []
        
    def load_api_keys(self):
        """Load API keys from file"""
        keys = {}
        config_file = os.path.expanduser('~/.blackglass/api_keys.json')
        if os.path.exists(config_file):
            with open(config_file, 'r') as f:
                keys = json.load(f)
        return keys
    
    def add_timeline(self, description, data=None):
        """Add timeline entry"""
        entry = {
            'timestamp': datetime.now().isoformat(),
            'description': description,
            'data': data
        }
        self.discovery_timeline.append(entry)
        print(f"{Y}[TIMELINE]{RESET} {description}")
        
    def add_evidence(self, source, data, confidence=0.8):
        """Add evidence with confidence score"""
        evidence = {
            'source': source,
            'data': data,
            'confidence': confidence,
            'timestamp': datetime.now().isoformat()
        }
        self.evidence.append(evidence)
        self.persona['confidence'] = (self.persona['confidence'] + confidence) / 2
        
    def extract_from_username(self, username):
        """REAL username enumeration across platforms"""
        self.add_timeline(f"Starting username enumeration for: {username}")
        
        platforms = {
            'github': f"https://api.github.com/users/{username}",
            'twitter': f"https://api.twitter.com/2/users/by/username/{username}",
            'instagram': f"https://www.instagram.com/{username}/?__a=1",
            'reddit': f"https://www.reddit.com/user/{username}/about.json",
            'linkedin': f"https://www.linkedin.com/in/{username}",
            'facebook': f"https://www.facebook.com/{username}",
            'tiktok': f"https://www.tiktok.com/@{username}",
            'youtube': f"https://www.youtube.com/@{username}",
            'pinterest': f"https://www.pinterest.com/{username}",
            'twitch': f"https://api.twitch.tv/helix/users?login={username}",
            'steam': f"https://steamcommunity.com/id/{username}",
            'discord': f"https://discord.com/users/{username}",
            'telegram': f"https://t.me/{username}",
            'spotify': f"https://open.spotify.com/user/{username}",
            'medium': f"https://medium.com/@{username}",
            'devto': f"https://dev.to/{username}",
            'hackernews': f"https://news.ycombinator.com/user?id={username}",
            'producthunt': f"https://www.producthunt.com/@{username}",
            'keybase': f"https://keybase.io/{username}",
            'replit': f"https://replit.com/@{username}",
            'codepen': f"https://codepen.io/{username}",
            'jsfiddle': f"https://jsfiddle.net/user/{username}",
            'pastebin': f"https://pastebin.com/u/{username}",
            'gitlab': f"https://gitlab.com/{username}",
            'bitbucket': f"https://bitbucket.org/{username}",
            'wordpress': f"https://{username}.wordpress.com",
            'tumblr': f"https://{username}.tumblr.com",
            'blogger': f"https://{username}.blogspot.com"
        }
        
        found = []
        with ThreadPoolExecutor(max_workers=10) as executor:
            futures = []
            for platform, url in platforms.items():
                futures.append(executor.submit(self.check_platform, platform, url))
            
            for future in futures:
                result = future.result()
                if result:
                    found.append(result)
                    self.add_evidence(f"username_{result['platform']}", result, 0.85)
                    
        self.persona['usernames'].append({'username': username, 'platforms': found})
        self.add_timeline(f"Found {len(found)} platforms for username {username}")
        
        return found
    
    def check_platform(self, platform, url):
        """Check if username exists on platform"""
        try:
            headers = {'User-Agent': 'Mozilla/5.0'}
            response = self.session.get(url, headers=headers, timeout=5)
            
            if response.status_code == 200:
                # Extract profile info if available
                profile_data = {}
                if platform == 'github':
                    data = response.json()
                    profile_data = {
                        'name': data.get('name'),
                        'email': data.get('email'),
                        'location': data.get('location'),
                        'bio': data.get('bio'),
                        'public_repos': data.get('public_repos'),
                        'followers': data.get('followers'),
                        'created_at': data.get('created_at')
                    }
                elif platform == 'reddit':
                    data = response.json()
                    profile_data = {
                        'name': data['data'].get('name'),
                        'created': datetime.fromtimestamp(data['data'].get('created_utc', 0)).isoformat(),
                        'link_karma': data['data'].get('link_karma'),
                        'comment_karma': data['data'].get('comment_karma')
                    }
                
                return {'platform': platform, 'url': url, 'exists': True, 'profile': profile_data}
        except:
            pass
        return None
    
    def extract_from_email(self, email):
        """REAL email intelligence"""
        self.add_timeline(f"Starting email intelligence for: {email}")
        
        results = {}
        
        # Parse email
        username = email.split('@')[0]
        domain = email.split('@')[1]
        
        results['username'] = username
        results['domain'] = domain
        
        # Check Gravatar
        hash = hashlib.md5(email.lower().encode()).hexdigest()
        gravatar_url = f"https://www.gravatar.com/avatar/{hash}"
        try:
            response = self.session.get(gravatar_url)
            if response.status_code == 200 and len(response.content) > 100:
                results['gravatar'] = gravatar_url
                self.add_evidence('gravatar', {'email': email, 'url': gravatar_url}, 0.9)
        except:
            pass
        
        # Check HaveIBeenPwned
        try:
            hibp_url = f"https://haveibeenpwned.com/account/{email}"
            response = self.session.get(hibp_url)
            if "Oh no — pwned!" in response.text:
                # Parse breaches
                soup = BeautifulSoup(response.text, 'html.parser')
                breaches = []
                for breach in soup.find_all('div', class_='pwnedCompany'):
                    name = breach.find('h3')
                    if name:
                        breaches.append(name.text.strip())
                results['breaches'] = breaches
                self.add_evidence('hibp', {'email': email, 'breaches': breaches}, 0.95)
        except:
            pass
        
        # Check EmailRep
        try:
            emailrep_url = f"https://emailrep.io/{email}"
            response = self.session.get(emailrep_url, headers={'Key': 'public'})
            if response.status_code == 200:
                data = response.json()
                results['reputation'] = data
                self.add_evidence('emailrep', data, 0.8)
        except:
            pass
        
        # Domain investigation
        try:
            domain_info = whois.whois(domain)
            results['domain_whois'] = {
                'registrar': domain_info.registrar,
                'creation_date': str(domain_info.creation_date),
                'expiration_date': str(domain_info.expiration_date),
                'name_servers': domain_info.name_servers
            }
        except:
            pass
        
        self.persona['emails'].append({'email': email, 'data': results})
        self.add_timeline(f"Email intelligence complete for {email}")
        
        return results
    
    def extract_from_phone(self, phone):
        """REAL phone number intelligence"""
        self.add_timeline(f"Starting phone intelligence for: {phone}")
        
        results = {}
        
        # Clean phone number
        clean = re.sub(r'[^0-9+]', '', phone)
        
        try:
            # Parse with phonenumbers
            parsed = phonenumbers.parse(clean, None)
            
            results['country'] = geocoder.description_for_number(parsed, 'en')
            results['carrier'] = carrier.name_for_number(parsed, 'en')
            results['timezone'] = timezone.time_zones_for_number(parsed)
            results['valid'] = phonenumbers.is_valid_number(parsed)
            results['possible'] = phonenumbers.is_possible_number(parsed)
            results['formatted'] = phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.INTERNATIONAL)
            
            self.add_evidence('phonenumbers', results, 0.9)
            
            # Check spam databases
            spam_urls = [
                f"https://800notes.com/Phone.aspx/{clean}",
                f"https://spamcalls.net/en/search/{clean}",
                f"https://www.shouldianswer.com/phone-number/{clean}"
            ]
            
            for url in spam_urls:
                try:
                    response = self.session.get(url, timeout=3)
                    if response.status_code == 200:
                        results['spam_reports'] = url
                        break
                except:
                    pass
            
            # Check app associations
            app_urls = {
                'whatsapp': f"https://wa.me/{clean}",
                'telegram': f"https://t.me/+{clean}",
                'signal': f"https://signal.me/#p/+{clean}",
                'viber': f"viber://add?number={clean}"
            }
            
            results['apps'] = {}
            for app, url in app_urls.items():
                try:
                    response = self.session.head(url, timeout=2)
                    if response.status_code == 200:
                        results['apps'][app] = 'likely_registered'
                except:
                    results['apps'][app] = 'unknown'
                    
        except Exception as e:
            results['error'] = str(e)
        
        self.persona['phones'].append({'phone': phone, 'data': results})
        self.add_timeline(f"Phone intelligence complete for {phone}")
        
        return results
    
    def extract_from_domain(self, domain):
        """REAL domain intelligence"""
        self.add_timeline(f"Starting domain intelligence for: {domain}")
        
        results = {}
        
        # DNS records
        try:
            results['ip'] = socket.gethostbyname(domain)
            self.add_evidence('dns_a', {'domain': domain, 'ip': results['ip']}, 1.0)
        except:
            pass
        
        # WHOIS
        try:
            w = whois.whois(domain)
            results['whois'] = {
                'registrar': w.registrar,
                'creation_date': str(w.creation_date),
                'expiration_date': str(w.expiration_date),
                'name_servers': w.name_servers,
                'emails': w.emails
            }
            self.add_evidence('whois', results['whois'], 0.95)
        except:
            pass
        
        # MX Records
        try:
            mx_records = dns.resolver.resolve(domain, 'MX')
            results['mx'] = [str(x.exchange) for x in mx_records]
        except:
            pass
        
        # TXT Records
        try:
            txt_records = dns.resolver.resolve(domain, 'TXT')
            results['txt'] = [str(x) for x in txt_records]
        except:
            pass
        
        # SecurityTrails (if API key)
        if 'securitytrails' in self.api_keys:
            try:
                headers = {'APIKEY': self.api_keys['securitytrails']}
                url = f"https://api.securitytrails.com/v1/domain/{domain}"
                response = self.session.get(url, headers=headers)
                if response.status_code == 200:
                    results['securitytrails'] = response.json()
            except:
                pass
        
        # VirusTotal (if API key)
        if 'virustotal' in self.api_keys:
            try:
                url = f"https://www.virustotal.com/api/v3/domains/{domain}"
                headers = {'x-apikey': self.api_keys['virustotal']}
                response = self.session.get(url, headers=headers)
                if response.status_code == 200:
                    results['virustotal'] = response.json()
            except:
                pass
        
        self.add_timeline(f"Domain intelligence complete for {domain}")
        return results
    
    def breach_lookup(self, query):
        """Check if email/username appears in breaches"""
        self.add_timeline(f"Checking breaches for: {query}")
        
        results = {}
        
        # Public breach databases
        breach_sites = [
            f"https://scylla.so/search?q={query}",
            f"https://breachdirectory.org/?query={query}",
            f"https://leakcheck.net/search?query={query}",
            f"https://dehashed.com/search?query={query}",
            f"https://snusbase.com/search?query={query}"
        ]
        
        for site in breach_sites:
            try:
                response = self.session.get(site, timeout=5)
                if response.status_code == 200 and "found" in response.text.lower():
                    results[site] = "possible breach found"
            except:
                pass
        
        # IntelX (if API key)
        if 'intelx' in self.api_keys:
            try:
                url = f"https://2.intelx.io/phone/search?term={query}&maxresults=50&target=breach&timeout=5"
                headers = {'x-key': self.api_keys['intelx']}
                response = self.session.get(url, headers=headers)
                if response.status_code == 200:
                    results['intelx'] = response.json()
            except:
                pass
        
        self.add_evidence('breaches', results, 0.7)
        return results
    
    def shodan_lookup(self, ip):
        """Shodan intelligence (requires API key)"""
        if 'shodan' not in self.api_keys:
            return {"error": "No Shodan API key"}
        
        try:
            api = shodan.Shodan(self.api_keys['shodan'])
            results = api.host(ip)
            self.add_evidence('shodan', results, 0.9)
            return results
        except Exception as e:
            return {"error": str(e)}
    
    def generate_full_dossier(self):
        """Generate complete dossier like the Doxbin example"""
        dossier = {
            "doxLog": {
                "target": {
                    "primaryAlias": self.target,
                    "legalName": self.persona.get('legal_name', 'Unknown'),
                    "status": "ACTIVE",
                    "threatLevel": "MEDIUM" if self.persona['confidence'] > 0.7 else "LOW",
                    "source": "OSINT Aggregation",
                    "lastVerified": datetime.now().isoformat()
                },
                "personalIdentification": {
                    "fullName": self.persona.get('legal_name'),
                    "dateOfBirth": self.persona.get('dob'),
                    "age": self.persona.get('age'),
                    "ssn": self.persona.get('financials', {}).get('ssn'),
                    "addresses": self.persona.get('addresses', [])
                },
                "contactInformation": {
                    "phones": self.persona.get('phones', []),
                    "emails": self.persona.get('emails', [])
                },
                "financialInformation": self.persona.get('financials', {}),
                "discoveryTimeline": self.discovery_timeline,
                "evidence": self.evidence,
                "confidence": self.persona['confidence'],
                "verification": {
                    "sources": len(self.evidence),
                    "averageConfidence": self.persona['confidence'],
                    "timestamp": datetime.now().isoformat()
                }
            }
        }
        
        return dossier
    
    def run_full_recon(self, target):
        """Run complete reconnaissance on target"""
        self.target = target
        
        print(f"{BOLD}{R}🔥 BLACKGLASS-REAL - COMPLETE RECONNAISSANCE 🔥{RESET}\n")
        print(f"{C}Target: {target}{RESET}\n")
        
        # Determine target type
        if '@' in target:
            self.target_type = 'email'
            self.add_timeline(f"Target identified as EMAIL")
            email_data = self.extract_from_email(target)
            if 'username' in email_data:
                self.extract_from_username(email_data['username'])
            self.breach_lookup(target)
            
        elif re.match(r'^[\d\+\-\(\) ]+$', target):
            self.target_type = 'phone'
            self.add_timeline(f"Target identified as PHONE")
            phone_data = self.extract_from_phone(target)
            
        elif '.' in target and ' ' not in target:
            self.target_type = 'domain'
            self.add_timeline(f"Target identified as DOMAIN")
            domain_data = self.extract_from_domain(target)
            if 'ip' in domain_data:
                self.shodan_lookup(domain_data['ip'])
                
        else:
            self.target_type = 'username'
            self.add_timeline(f"Target identified as USERNAME")
            self.extract_from_username(target)
            # Also try as email (username+common domains)
            common_domains = ['gmail.com', 'yahoo.com', 'hotmail.com', 'outlook.com']
            for domain in common_domains:
                self.breach_lookup(f"{target}@{domain}")
        
        # Generate final dossier
        dossier = self.generate_full_dossier()
        
        # Save to file
        filename = f"dossier_{target}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(filename, 'w') as f:
            json.dump(dossier, f, indent=2)
        
        print(f"\n{G}[✓] Full reconnaissance complete!{RESET}")
        print(f"{C}Evidence collected: {len(self.evidence)} items{RESET}")
        print(f"{C}Confidence: {self.persona['confidence']:.2f}{RESET}")
        print(f"{C}Dossier saved to: {filename}{RESET}")
        
        return dossier
    
    def menu(self):
        """Interactive menu"""
        while True:
            os.system('clear')
            print(f"""{R}
╔══════════════════════════════════════════════════════════════════════════╗
║                    BLACKGLASS-REAL - ACTUAL DATA EXTRACTION              ║
║                            【黑玻璃】- REAL DOXING                        ║
╚══════════════════════════════════════════════════════════════════════════╝{RESET}
            """)
            
            print(f"{BOLD}{C}╔══════════════════════════════════════════════════════════╗{RESET}")
            print(f"{BOLD}{C}║                    MAIN MENU                              ║{RESET}")
            print(f"{BOLD}{C}╠══════════════════════════════════════════════════════════╣{RESET}")
            print(f"{BOLD}{C}║  {W}[01]{RESET} Set Target (email/phone/username/domain)     ║{RESET}")
            print(f"{BOLD}{C}║  {W}[02]{RESET} Run Username Enumeration                      ║{RESET}")
            print(f"{BOLD}{C}║  {W}[03]{RESET} Email Intelligence                            ║{RESET}")
            print(f"{BOLD}{C}║  {W}[04]{RESET} Phone Intelligence                            ║{RESET}")
            print(f"{BOLD}{C}║  {W}[05]{RESET} Domain Intelligence                           ║{RESET}")
            print(f"{BOLD}{C}║  {W}[06]{RESET} Breach Database Check                         ║{RESET}")
            print(f"{BOLD}{C}║  {W}[07]{RESET} Shodan Lookup (requires API)                  ║{RESET}")
            print(f"{BOLD}{C}║  {W}[08]{RESET} Generate Full Dossier                         ║{RESET}")
            print(f"{BOLD}{C}║  {W}[09]{RESET} Run Full Reconnaissance                       ║{RESET}")
            print(f"{BOLD}{C}║  {W}[10]{RESET} View Evidence                                 ║{RESET}")
            print(f"{BOLD}{C}║  {W}[11]{RESET} Configure API Keys                            ║{RESET}")
            print(f"{BOLD}{C}║  {W}[00]{RESET} Exit                                          ║{RESET}")
            print(f"{BOLD}{C}╚══════════════════════════════════════════════════════════╝{RESET}")
            print()
            
            choice = input(f"{BOLD}{R}BLACKGLASS-REAL@target:~# {RESET}").strip()
            
            if choice == '1' or choice == '01':
                target = input(f"{Y}Enter target: {RESET}").strip()
                if target:
                    self.target = target
                    print(f"{G}[✓] Target set to: {target}{RESET}")
                input("Press Enter to continue...")
                
            elif choice == '2' or choice == '02':
                if not self.target:
                    print(f"{R}[!] No target set{RESET}")
                else:
                    self.extract_from_username(self.target)
                input("Press Enter to continue...")
                
            elif choice == '3' or choice == '03':
                if not self.target:
                    print(f"{R}[!] No target set{RESET}")
                elif '@' not in self.target:
                    print(f"{R}[!] Target must be an email{RESET}")
                else:
                    self.extract_from_email(self.target)
                input("Press Enter to continue...")
                
            elif choice == '4' or choice == '04':
                if not self.target:
                    print(f"{R}[!] No target set{RESET}")
                else:
                    self.extract_from_phone(self.target)
                input("Press Enter to continue...")
                
            elif choice == '5' or choice == '05':
                if not self.target:
                    print(f"{R}[!] No target set{RESET}")
                else:
                    self.extract_from_domain(self.target)
                input("Press Enter to continue...")
                
            elif choice == '6' or choice == '06':
                if not self.target:
                    print(f"{R}[!] No target set{RESET}")
                else:
                    self.breach_lookup(self.target)
                input("Press Enter to continue...")
                
            elif choice == '7' or choice == '07':
                if not self.target:
                    print(f"{R}[!] No target set{RESET}")
                else:
                    ip = input(f"{Y}Enter IP address (or press Enter to use target): {RESET}").strip()
                    if not ip:
                        ip = self.target
                    self.shodan_lookup(ip)
                input("Press Enter to continue...")
                
            elif choice == '8' or choice == '08':
                dossier = self.generate_full_dossier()
                print(json.dumps(dossier, indent=2))
                input("Press Enter to continue...")
                
            elif choice == '9' or choice == '09':
                if not self.target:
                    print(f"{R}[!] No target set{RESET}")
                else:
                    self.run_full_recon(self.target)
                input("Press Enter to continue...")
                
            elif choice == '10':
                print(json.dumps(self.evidence, indent=2))
                input("Press Enter to continue...")
                
            elif choice == '11':
                self.configure_apis()
                
            elif choice == '0' or choice == '00':
                print(f"{R}[!] Exiting...{RESET}")
                break
    
    def configure_apis(self):
        """Configure API keys"""
        print(f"{C}Configure API Keys{RESET}")
        print("1. Shodan")
        print("2. Censys")
        print("3. SecurityTrails")
        print("4. VirusTotal")
        print("5. IntelX")
        print("6. Back")
        
        choice = input("Select: ").strip()
        
        keys = self.api_keys.copy()
        if choice == '1':
            keys['shodan'] = input("Enter Shodan API key: ").strip()
        elif choice == '2':
            keys['censys_id'] = input("Enter Censys ID: ").strip()
            keys['censys_secret'] = input("Enter Censys Secret: ").strip()
        elif choice == '3':
            keys['securitytrails'] = input("Enter SecurityTrails API key: ").strip()
        elif choice == '4':
            keys['virustotal'] = input("Enter VirusTotal API key: ").strip()
        elif choice == '5':
            keys['intelx'] = input("Enter IntelX API key: ").strip()
        
        # Save to file
        os.makedirs(os.path.expanduser('~/.blackglass'), exist_ok=True)
        with open(os.path.expanduser('~/.blackglass/api_keys.json'), 'w') as f:
            json.dump(keys, f, indent=2)
        
        self.api_keys = keys
        print(f"{G}[✓] API keys saved{RESET}")
        input("Press Enter to continue...")

def main():
    try:
        bg = BlackGlassReal()
        bg.menu()
    except KeyboardInterrupt:
        print(f"\n{Y}[!] Interrupted{RESET}")
        sys.exit(0)

if __name__ == "__main__":
    main()