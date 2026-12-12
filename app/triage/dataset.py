"""

Five intents, template-based rows. Templates mix English and
Hinglish because real customers write both. Action templates are
specific ("my order", an order id, a command); policy templates
are general questions about rules. Keeping that separation is
what lets the model tell "refund for order 498" (action) apart
from "how long does a refund take?" (policy).

Known limit: template data inflates test accuracy, because train
and test rows come from the same templates. The golden-set eval
in app/agent/eval_agent.py is the honest measurement.
"""

import random, csv, os

random.seed(42)

PRODUCTS = ["shoes", "t-shirt", "earbuds", "watch", "backpack", "bottle"]

TEMPLATES = {
    "order_status": [
        "Where is my order?",
        "Tell me the status of order #{oid}",
        "When will my {p} arrive?",
        "My {p} order has not arrived yet",
        "What is the delivery date for order #{oid}?",
        "Track my order please",
        "Has order #{oid} been delivered or not?",
        "Where is my parcel stuck?",
        "How much time will shipping take?",
        "When will I receive my {p} order?",
        "Where is my order {oid}?",
        "What is the status of order {oid}?",
        "Order {oid} kahan hai?",
        "Mera order kab aayega?",
        "Order {oid} deliver hua ya nahi?",
    ],

    "return": [
        "I want to return my {p}",
        "I want to return this {p} because the size is incorrect",
        "How can I return order #{oid}?",
        "I didn't like the {p}, I want to return it",
        "I want to send this item back",
        "When will the return pickup arrive?",
        "I received the wrong {p}, I want to return it",
        "I don't want this product, please take it back",
        "I want to place a return request for order #{oid}",
        "The colour of my {p} is different, I want to return it",
        "I want to return order {oid}",
        "Return order {oid}",
        "Order {oid} wapas karna hai",
        "Mujhe ye {p} return karna hai",
        "Return pickup kab aayega?",
        "Order {oid} return karna hai",
        "Ye {p} wapas karna hai",
        "Return kar do order {oid}",
    ],

    "refund": [
        "When will I receive my refund?",
        "When will I get my money back for order #{oid}?",
        "What is the status of my refund?",
        "I returned the item but haven't received my refund",
        "Please return my money",
        "How many days will the refund take?",
        "I want a refund for my {p}",
        "Refund for order {oid}",
        "I want a refund for order {oid}",
        "Order {oid} ka paisa wapas chahiye",
        "Mera refund kab aayega?",
        "Paisa wapas karo order {oid} ka",
        "My refund has been pending for many days",
        "When will the money be credited to my account?",
        "Has the refund been initiated for order #{oid}?",
        "Order {oid} ka refund chahiye",
        "Mera paisa wapas karo",
        "Refund kar do order {oid} ka",
    ],

    "replacement": [
        "My {p} is defective, please replace it",
        "The item is damaged, I need a replacement",
        "My {p} is broken, please send another one",
        "Replacement for order {oid}",
        "I want a replacement for order {oid}",
        "Order {oid} ka replacement chahiye",
        "Ye {p} kharab hai, dusra bhej do",
        "I received the wrong size, I want an exchange",
        "The product is defective, please replace it",
        "The colour of this item has faded, send another one",
        "My {p} is not working, I need a replacement",
        "I received the wrong item, please send the correct one",
        "Can I exchange my {p}?",
        "I received a damaged item in order #{oid}",
        "Order {oid} replace kar do",
        "Replacement chahiye order {oid} ka",
        "Ye {p} kharab hai replacement bhej do",
    ],

    "policy_question": [
        "What is your return policy?",
        "How many days does a refund take?",
        "Can I return an item after 10 days?",
        "Which items are non-returnable?",
        "Tell me about your replacement policy",
        "Can I return an item without a bill?",
        "What does your return policy say?",
        "How does a refund work for EMI orders?",
        "Can sale items be returned?",
        "What is the warranty period for {p}?",
        "What is the return policy?",
        "How long does it take for the money to be refunded?",
        "Which account will receive my refund if I paid through UPI?",
        "How are refunds above Rs. 5,000 approved?",
        "Can I exchange the size of my T-shirt?",
        "How many months is the warranty for earbuds?",
        "When will my parcel arrive?",
        "Return policy kya hai?",
        "Refund kitne din me aata hai?",
    ],
}


def build_rows():
    rows = []

    for intent, temps in TEMPLATES.items():
        for t in temps:
            for p in random.sample(PRODUCTS, 5):
                rows.append(
                    (t.format(p=p, oid=random.randint(100, 500)), intent)
                )

    random.shuffle(rows)
    return rows


if __name__ == "__main__":
    rows = build_rows()

    os.makedirs("data", exist_ok=True)

    with open("data/triage_data.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["text", "intent"])
        w.writerows(rows)

    print("ROWS", len(rows))
