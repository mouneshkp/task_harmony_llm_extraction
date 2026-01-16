import json
import time
import os
from dotenv import load_dotenv
from groq import Groq
from schemas import ShipmentExtraction
from prompts import BASE_PROMPT_V3
from tqdm import tqdm

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))


def call_llm(prompt, retries=3):
    for attempt in range(retries):
        try:
            response = client.chat.completions.create(
                model="llama-3.1-70b-versatile",
                messages=[{"role": "user", "content": prompt}],
                temperature=0
            )
            return json.loads(response.choices[0].message.content)
        except Exception:
            time.sleep(2 ** attempt)
    return None


def load_ports():
    with open("port_codes_reference.json") as f:
        return json.load(f)


def find_port_name(code, ports):
    for p in ports:
        if p["code"] == code:
            return p["name"]
    return None


def main():
    ports = load_ports()

    with open("emails_input.json") as f:
        emails = json.load(f)

    results = []

    for email in tqdm(emails):
        prompt = BASE_PROMPT_V3.format(
            subject=email["subject"],
            body=email["body"],
            ports=json.dumps(ports)
        )

        extracted = call_llm(prompt)

        if extracted is None:
            results.append(
                ShipmentExtraction(
                    id=email["id"],
                    product_line=None,
                    origin_port_code=None,
                    origin_port_name=None,
                    destination_port_code=None,
                    destination_port_name=None,
                    incoterm=None,
                    cargo_weight_kg=None,
                    cargo_cbm=None,
                    is_dangerous=None
                ).dict()
            )
            continue

        origin_code = extracted.get("origin_port_code")
        dest_code = extracted.get("destination_port_code")

        product_line = None
        if dest_code and dest_code.startswith("IN"):
            product_line = "pl_sea_import_lcl"
        elif origin_code and origin_code.startswith("IN"):
            product_line = "pl_sea_export_lcl"

        result = ShipmentExtraction(
            id=email["id"],
            product_line=product_line,
            origin_port_code=origin_code,
            origin_port_name=find_port_name(origin_code, ports),
            destination_port_code=dest_code,
            destination_port_name=find_port_name(dest_code, ports),
            incoterm=extracted.get("incoterm"),
            cargo_weight_kg=extracted.get("cargo_weight_kg"),
            cargo_cbm=extracted.get("cargo_cbm"),
            is_dangerous=extracted.get("is_dangerous", False)
        )

        results.append(result.dict())

    with open("output.json", "w") as f:
        json.dump(results, f, indent=2)


if __name__ == "__main__":
    main()
