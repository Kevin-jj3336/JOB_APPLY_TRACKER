from datetime import date, datetime
from skeleton import Company, Job

def ask_str(prompt: str, default: str | None = None) -> str | None:
    while True:
        raw = input(f"{prompt}" + (f" [{default}]" if default else "") + ": ").strip()
        if raw == "":
            return default
        return raw
    
def ask_date(prompt: str, default: date | None = None) -> date | None:
    while True:
        raw = input(f"{prompt} (YYYY-MM-DD)" + (f" [{default}]" if default else "") + ": ").strip()

        if raw == "":
            return default

        try:
            if len(raw) == 4:  # 0310 → 当年
                year = date.today().year
                return datetime.strptime(f"{year}-{raw[:2]}-{raw[2:]}", "%Y-%m-%d").date()

            return datetime.strptime(raw, "%Y-%m-%d").date()
        except ValueError:
            print("❌ 日期格式错误，请重新输入")

def ask_bool(prompt: str, default: bool = False) -> bool:
    while True:
        raw = input(f"{prompt} (y/n) [{'y' if default else 'n'}]: ").lower().strip()

        if raw == "":
            return default
        if raw in ["y", "yes"]:
            return True
        if raw in ["n", "no"]:
            return False

        print("请输入 y 或 n")

def ask_int(prompt: str, default: int | None = None) -> int:
    while True:
        hint = f" [{default}]" if default is not None else ""
        raw = input(f"{prompt}{hint}: ").strip()

        if raw == "":
            if default is not None:
                return default
            print("❌ 请输入一个整数")
            continue

        try:
            return int(raw)
        except ValueError:
            print("❌ 输入必须是整数")

def ask_choice(prompt: str, options: list[str]) -> int:
    print(prompt)
    for i, opt in enumerate(options, 1):
        print(f"{i}. {opt}")

    while True:
        raw = input("选择编号: ").strip()
        if raw.isdigit() and 1 <= int(raw) <= len(options):
            return int(raw) - 1
        print("❌ 输入无效")