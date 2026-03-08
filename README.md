# career-agent
AI-powered LinkedIn automation tool for software engineers - Automate networking, job search, and career growth with human-like behavior

# LinkedIn Career Agent 🤖

[![GitHub stars](https://img.shields.io/github/stars/YOUR_USERNAME/linkedin-career-agent)](https://github.com/YOUR_USERNAME/linkedin-career-agent/stargazers)
[![GitHub license](https://img.shields.io/github/license/YOUR_USERNAME/linkedin-career-agent)](https://github.com/YOUR_USERNAME/linkedin-career-agent/blob/main/LICENSE)
[![Python 3.11](https://img.shields.io/badge/python-3.11-blue.svg)](https://www.python.org/downloads/release/python-3117/)
[![Node.js 18](https://img.shields.io/badge/node-18.x-green.svg)](https://nodejs.org/)

An intelligent automation tool that helps software engineers manage their LinkedIn networking, job search, and career growth with human-like behavior and safety limits.

## 🎯 Features

- **Smart Profile Analysis**: Creates personalized career roadmap based on your skills and goals
- **Automated Networking**: Sends personalized connection requests to relevant professionals
- **Daily Engagement**: Views profiles, likes posts, and comments naturally
- **Job Search Automation**: Finds and applies to relevant positions
- **Daily Highlights**: Comprehensive 15-minute daily summary
- **Human-like Behavior**: Random delays, activity patterns, and natural interactions
- **Safety First**: Respects LinkedIn limits to prevent account restrictions

## 📋 Prerequisites

- macOS (Intel or Apple Silicon), Linux, or Windows with WSL2
- Docker Desktop (recommended) or Python 3.11+ and Node.js 18+
- OpenAI API key (optional but recommended)
- LinkedIn account (use with caution)

## 🚀 Quick Start with Docker

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/linkedin-career-agent.git
cd linkedin-career-agent

# Copy environment variables
cp .env.example .env
# Edit .env with your API keys

# Run with Docker Compose
docker-compose up --build