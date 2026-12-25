"""LinkGuard: a basic DNotifier agent with one custom tool.

The agent receives a link in plain language, calls the link.check tool,
and explains the result in simple words.

Usage:
    python3 main.py
    python3 main.py "Is this link safe? http://192.168.1.1/login/verify"
"""

import asyncio
import ipaddress
import sys
from urllib.parse import urlparse

from dnotifier import define_agent

from config import create_client

SUSPICIOUS_WORDS = (
    "login",
    "verify",
    "secure",
    "update",
    "account",
    "password",
    "bank",
    "free",
    "prize",
)


def check_link(url: str) -> dict:
    """Score a link with simple, explainable rules. Higher means riskier."""
    candidate = url.strip()
    if "://" not in candidate:
        candidate = "http://" + candidate

    parsed = urlparse(candidate)
    host = (parsed.hostname or "").lower()
    full = candidate.lower()

    score = 0
    reasons = []

    if parsed.scheme != "https":
        score += 2
        reasons.append("The link does not use HTTPS.")

    is_ip_host = False
    try:
        ipaddress.ip_address(host)
        is_ip_host = True
        score += 2
        reasons.append("The link uses an IP address instead of a domain name.")
    except ValueError:
        pass

    if "@" in candidate:
        score += 2
        reasons.append("The link contains an @ sign, which can hide the real destination.")

    if host.startswith("xn--") or ".xn--" in host:
        score += 2
        reasons.append("The domain uses punycode, which can imitate a known brand.")

    if not is_ip_host and host.count(".") >= 3:
        score += 1
        reasons.append("The link has many subdomains.")

    if host.count("-") >= 2:
        score += 1
        reasons.append("The domain contains several hyphens.")

    if len(candidate) > 75:
        score += 1
        reasons.append("The link is unusually long.")

    found_words = [word for word in SUSPICIOUS_WORDS if word in full]
    if found_words:
        score += 1
        reasons.append(
            "The link contains attention-grabbing words: " + ", ".join(found_words) + "."
        )

    if score >= 4:
        level = "high"
        advice = "Do not open it and never enter a password or bank details there."
    elif score >= 2:
        level = "medium"
        advice = "Be careful. Open the official website or app yourself instead of using this link."
    else:
        level = "low"
        advice = "No common warning signs were found, but that does not prove the link is safe."

    if not reasons:
        reasons.append("No common warning signs were found.")

    return {
        "url": url,
        "risk_score": score,
        "risk_level": level,
        "reasons": reasons,
        "advice": advice,
    }


async def run_link_check(args, context):
    # A tool is a function in your own code that the agent may call.
    return check_link(args["url"])


async def main() -> int:
    question = " ".join(sys.argv[1:]) or (
        "Is this link safe? http://192.168.1.1/login/verify-account"
    )
    notifier = create_client()
    try:
        # 1. Connect with your project's keys.
        try:
            await notifier.connect()
        except Exception as error:
            print(f"Could not connect: {error}", file=sys.stderr)
            print(
                "Check DNOTIFIER_APP_ID and DNOTIFIER_SECRET in your .env file, "
                "and your internet connection.",
                file=sys.stderr,
            )
            return 1
        print("Connected to DNotifier.")

        if not notifier.ai_enabled:
            print(
                "AI features are not enabled on this project. "
                "Agents need a paid plan: https://www.dnotifier.com/pricing/",
                file=sys.stderr,
            )
            return 1

        # 2. Give the agent one tool from your own code.
        link_check = notifier.tools.register(
            {
                "name": "link.check",
                "description": "Check a URL for common phishing warning signs",
                "inputSchema": {
                    "type": "object",
                    "properties": {"url": {"type": "string"}},
                    "required": ["url"],
                },
                "execute": run_link_check,
            }
        )

        # 3. An agent is instructions, a model, and the tools it may use.
        agent = define_agent(
            name="linkguard",
            instructions=(
                "You are LinkGuard, a friendly link safety assistant. "
                "Whenever the user gives you a URL, use link.check before answering. "
                "Explain the risk level, the reasons, and the advice in simple words. "
                "Never say a link is definitely safe. "
                "If the user gives no URL, ask them to share one example link."
            ),
            provider="open_ai",
            model="gpt-4o-mini",
            tools=[link_check],
            permissions={"link.check": ["execute"]},
            observability=True,
        )

        # 4. Run it.
        print(f"You: {question}")
        result = await notifier.run_agent(agent, input=question)
        print(f"Agent: {result['output']}")
        print("See this run at https://app.dnotifier.com under Observe > Traces.")
        return 0
    except Exception as error:
        print(f"The agent run failed: {error}", file=sys.stderr)
        return 1
    finally:
        await notifier.disconnect()


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
