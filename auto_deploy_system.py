#!/usr/bin/env python3
"""
🚀 Auto Deploy System - Sistema di Deploy Completamente Automatico
Crea automaticamente repository GitHub, configura Vercel e deploya progetti
"""

import os
import sys
import json
import subprocess
import requests
from datetime import datetime
from pathlib import Path
import base64
import getpass

class AutoDeploySystem:
    def __init__(self):
        self.github_token = os.getenv('GITHUB_TOKEN')
        self.github_username = os.getenv('GITHUB_USERNAME')
        self.vercel_token = os.getenv('VERCEL_TOKEN')
        self.project_name = "trading-monitor"
        self.project_dir = Path.cwd()
        
    def print_status(self, message, emoji="📌"):
        """Print formatted status message"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"{emoji} [{timestamp}] {message}")
    
    def print_success(self, message):
        """Print success message"""
        self.print_status(message, "✅")
    
    def print_error(self, message):
        """Print error message"""
        self.print_status(message, "❌")
    
    def print_info(self, message):
        """Print info message"""
        self.print_status(message, "ℹ️")
    
    def check_credentials(self):
        """Check if required credentials are set"""
        self.print_info("Verificando credenziali...")
        
        if not self.github_token:
            self.print_error("GITHUB_TOKEN non impostato")
            self.print_info("Imposta con: export GITHUB_TOKEN=your_token")
            return False
        
        if not self.github_username:
            self.print_error("GITHUB_USERNAME non impostato")
            self.print_info("Imposta con: export GITHUB_USERNAME=your_username")
            return False
        
        if not self.vercel_token:
            self.print_error("VERCEL_TOKEN non impostato")
            self.print_info("Imposta con: export VERCEL_TOKEN=your_token")
            return False
        
        self.print_success("Credenziali verificate")
        return True
    
    def create_github_repo(self):
        """Create GitHub repository using API"""
        self.print_info(f"Creando repository GitHub: {self.github_username}/{self.project_name}")
        
        url = "https://api.github.com/user/repos"
        headers = {
            "Authorization": f"token {self.github_token}",
            "Accept": "application/vnd.github.v3+json"
        }
        
        data = {
            "name": self.project_name,
            "description": "Trading Monitor con Binance Referral Integration",
            "private": False,
            "auto_init": False
        }
        
        try:
            response = requests.post(url, headers=headers, json=data)
            
            if response.status_code == 201:
                self.print_success("Repository GitHub creato con successo")
                return response.json()['clone_url']
            elif response.status_code == 422:
                self.print_info("Repository esiste già, procedendo...")
                return f"https://github.com/{self.github_username}/{self.project_name}.git"
            else:
                self.print_error(f"Errore creazione repo: {response.status_code}")
                self.print_error(response.text)
                return None
                
        except Exception as e:
            self.print_error(f"Errore API GitHub: {str(e)}")
            return None
    
    def add_github_remote(self, repo_url):
        """Add GitHub remote to local repository"""
        self.print_info("Configurando remote GitHub...")
        
        try:
            # Check if remote exists
            result = subprocess.run(
                ["git", "remote", "get-url", "origin"],
                capture_output=True,
                text=True,
                cwd=self.project_dir
            )
            
            if result.returncode == 0:
                # Update existing remote
                subprocess.run(
                    ["git", "remote", "set-url", "origin", repo_url],
                    check=True,
                    cwd=self.project_dir
                )
                self.print_success("Remote GitHub aggiornato")
            else:
                # Add new remote
                subprocess.run(
                    ["git", "remote", "add", "origin", repo_url],
                    check=True,
                    cwd=self.project_dir
                )
                self.print_success("Remote GitHub aggiunto")
                
            return True
            
        except subprocess.CalledProcessError as e:
            self.print_error(f"Errore configurazione remote: {str(e)}")
            return False
    
    def push_to_github(self):
        """Push code to GitHub"""
        self.print_info("Pushando codice su GitHub...")
        
        try:
            # Add all files
            subprocess.run(
                ["git", "add", "."],
                check=True,
                cwd=self.project_dir
            )
            
            # Commit if there are changes
            result = subprocess.run(
                ["git", "diff", "--cached", "--quiet"],
                cwd=self.project_dir
            )
            
            if result.returncode != 0:
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                commit_message = f"Auto deploy: {timestamp}"
                subprocess.run(
                    ["git", "commit", "-m", commit_message],
                    check=True,
                    cwd=self.project_dir
                )
            
            # Push to GitHub
            subprocess.run(
                ["git", "push", "-u", "origin", "main"],
                check=True,
                cwd=self.project_dir
            )
            
            self.print_success("Codice pushato su GitHub")
            return True
            
        except subprocess.CalledProcessError as e:
            self.print_error(f"Errore push GitHub: {str(e)}")
            return False
    
    def create_vercel_project(self):
        """Create Vercel project using API"""
        self.print_info("Creando progetto Vercel...")
        
        url = "https://api.vercel.com/v1/projects"
        headers = {
            "Authorization": f"Bearer {self.vercel_token}",
            "Content-Type": "application/json"
        }
        
        data = {
            "name": self.project_name,
            "framework": "other"
        }
        
        try:
            response = requests.post(url, headers=headers, json=data)
            
            if response.status_code in [200, 201]:
                self.print_success("Progetto Vercel creato")
                return response.json()
            else:
                self.print_error(f"Errore creazione progetto Vercel: {response.status_code}")
                return None
                
        except Exception as e:
            self.print_error(f"Errore API Vercel: {str(e)}")
            return None
    
    def add_github_secrets(self, vercel_project):
        """Add Vercel secrets to GitHub repository"""
        self.print_info("Configurando GitHub Secrets...")
        
        url = f"https://api.github.com/repos/{self.github_username}/{self.project_name}/actions/secrets"
        headers = {
            "Authorization": f"token {self.github_token}",
            "Accept": "application/vnd.github.v3+json"
        }
        
        secrets = {
            "VERCEL_TOKEN": self.vercel_token,
            "VERCEL_ORG_ID": vercel_project.get('orgId', ''),
            "VERCEL_PROJECT_ID": vercel_project.get('id', '')
        }
        
        for secret_name, secret_value in secrets.items():
            if not secret_value:
                self.print_info(f"Saltando {secret_name} (valore vuoto)")
                continue
                
            # Encode secret value
            encoded_value = base64.b64encode(secret_value.encode()).decode()
            
            secret_data = {
                "name": secret_name,
                "value": encoded_value
            }
            
            try:
                response = requests.put(
                    f"{url}/{secret_name}",
                    headers=headers,
                    json=secret_data
                )
                
                if response.status_code in [201, 204]:
                    self.print_success(f"Secret {secret_name} aggiunto")
                else:
                    self.print_error(f"Errore aggiunta secret {secret_name}: {response.status_code}")
                    
            except Exception as e:
                self.print_error(f"Errore configurazione secret {secret_name}: {str(e)}")
    
    def deploy(self):
        """Execute complete auto deploy process"""
        self.print_status("🚀 INIZIO AUTO DEPLOY SYSTEM", "🚀")
        print("=" * 50)
        
        # Check credentials
        if not self.check_credentials():
            self.print_error("Credenziali mancanti. Impossibile procedere.")
            return False
        
        # Create GitHub repository
        repo_url = self.create_github_repo()
        if not repo_url:
            return False
        
        # Add GitHub remote
        if not self.add_github_remote(repo_url):
            return False
        
        # Push to GitHub
        if not self.push_to_github():
            return False
        
        # Create Vercel project
        vercel_project = self.create_vercel_project()
        if not vercel_project:
            self.print_info("Vercel project creation skipped (can be done manually)")
            vercel_project = {}
        
        # Add GitHub secrets
        if vercel_project:
            self.add_github_secrets(vercel_project)
        
        print("=" * 50)
        self.print_success("🎉 AUTO DEPLOY COMPLETATO!")
        self.print_info(f"Repository: https://github.com/{self.github_username}/{self.project_name}")
        self.print_info("GitHub Actions attiverà automaticamente il deploy su Vercel")
        
        return True

def main():
    """Main entry point"""
    print("""
    ╔════════════════════════════════════════════════════════╗
    ║     🚀 AUTO DEPLOY SYSTEM - Deploy Completamente Auto  ║
    ║     Crea GitHub Repo + Configura Vercel + Deploy        ║
    ╚════════════════════════════════════════════════════════╝
    """)
    
    # Check if running in correct directory
    if not Path('.git').exists():
        print("❌ Errore: Esegui questo script nella root del progetto Git")
        sys.exit(1)
    
    # Create deploy system instance
    deploy_system = AutoDeploySystem()
    
    # Execute deploy
    success = deploy_system.deploy()
    
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
