# LinkGuard - DNotifier Basic Agent

A basic AI agent built with **DNotifier** for **Workshop 1 (Project 1)**. You give it a link in plain language, and it checks that link for common phishing warning signs, then explains the risk in simple words.

Built with DNotifier: https://www.dnotifier.com/

## Project name

LinkGuard - DNotifier Basic Agent

## Short description

LinkGuard is a beginner friendly, tool-using agent, built the same way as the calculator agent shown in Workshop 1. The model understands your question and decides to call one custom Python tool, `link.check`. That tool scores the link with simple rules (no HTTPS, an IP address instead of a domain, an `@` sign, punycode, many subdomains or hyphens, a very long URL, and words like "login" or "verify"), and the agent replies with a low, medium, or high risk level, the reasons, and clear advice. It never claims a link is definitely safe.

Example questions:

- Is this link safe? http://192.168.1.1/login/verify-account
- Please check https://www.google.com
- Someone sent me this link, should I open it? http://secure-login-verify.example.com/account/update

## Language(s) used

- Python

## How it works

1. The app connects to DNotifier with your project keys.
2. It registers one custom tool, `link.check`, from `main.py`.
3. It defines one agent, `linkguard`, with instructions, the `gpt-4o-mini` model, that tool, and execute permission for it.
4. You ask a question containing a link. The model calls `link.check`, the Python function scores the link, and the agent explains the result.
5. Observability is on, so the run appears in the DNotifier dashboard under Observe > Traces.

## Project structure

```text
dnotifier-linkguard-agent/
|-- main.py              Agent definition, link.check tool, and run logic
|-- config.py            DNotifier client setup from environment variables
|-- test_link_check.py   Simple tests for the link scoring rules
|-- .env.example         Template for your keys (copy it to .env)
|-- .gitignore           Keeps .env and caches out of Git
|-- requirements.txt     Python dependencies
`-- README.md            This file
```

## Setup

You need Python 3.9 or newer, a DNotifier account and project with AI features enabled, and your project's App ID and Secret from https://app.dnotifier.com

```bash
git clone https://github.com/iemusama/dnotifier-linkguard-agent.git
cd dnotifier-linkguard-agent
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1` and copy with `Copy-Item .env.example .env`.

Open `.env` and add your own keys:

```env
DNOTIFIER_APP_ID=your-app-id
DNOTIFIER_SECRET=your-secret
DNOTIFIER_USER_ID=linkguard-basic-agent
```

Never commit your real `.env` file or share your secret. It is already listed in `.gitignore`.

## Run it

```bash
python3 main.py
python3 main.py "Is this link safe? http://192.168.1.1/login/verify-account"
python3 main.py "Please check https://www.google.com"
```

The first command runs a built-in example link, so you can see a high risk result straight away.

## Test the tool without DNotifier keys

The scoring rules are plain Python, so they can be tested on their own:

```bash
python3 -m unittest test_link_check.py -v
```

## My idea for the Workshop 2 project

For Workshop 2, I want to grow LinkGuard into a small security assistant with more than one tool, so it can check a link, explain the phishing signs it found, and suggest the safe next step. I also want it to send a DNotifier alert when a high risk link is detected, so the warning reaches the user even outside the terminal.

## Links

- DNotifier website: https://www.dnotifier.com/
- DNotifier dashboard: https://app.dnotifier.com/

## Author

Usama Shafiq
