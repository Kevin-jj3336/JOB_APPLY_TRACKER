from pathlib import Path
from skeleton import Company, normalize_key   # 你的类所在文件
from typing import Dict


DATA_DIR = Path("data/companies")
DATA_DIR.mkdir(parents=True, exist_ok=True)

def company_path(name: str) -> Path:
    cid = normalize_key(name)
    return DATA_DIR / f"{cid}.json"


def init_companies(company_list):
    created = 0
    skipped = 0

    for name in company_list:
        path = company_path(name)

        if path.exists():
            skipped += 1
            continue

        c = Company(name=name)
        c.save_json(str(path))
        created += 1

    print(f"创建 {created} 个公司")
    print(f"已存在 {skipped} 个公司")

from pathlib import Path
from typing import Dict, List

DATA_DIR = Path("data/companies")

def data_fetch_map(company_list: List[str]) -> Dict[str, Company]:
    out: Dict[str, Company] = {}

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    target_ids = {normalize_key(name) for name in company_list}

    for p in DATA_DIR.glob("*.json"):
        file_id = normalize_key(p.stem)

        if file_id not in target_ids:
            continue

        try:
            c = Company.load_json(str(p))
            out[c.company_id] = c
        except Exception as e:
            print(f"❌ 读取失败: {p.name} | {e}")

    return out


def save_data(Tracker: Dict[str, Company]):
    DATA_DIR = Path("data/companies")
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    for cid, company in Tracker.items():
        path = DATA_DIR / f"{cid}.json"
        company.save_json(str(path))

    print("✅ 所有公司已保存")


def data_fetch_all() -> Dict[str, Company]:
    out: Dict[str, Company] = {}

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    for p in DATA_DIR.glob("*.json"):
        try:
            c = Company.load_json(str(p))
            out[c.company_id] = c
        except Exception as e:
            print(f"❌ 读取失败: {p.name} | {e}")

    return out

# 状态列表（你希望统计的顺序）
STATUS_LIST = ["待投递", "已投递", "准备面试", "收到Offer", "被拒绝"]

def company_id(TRACKER):
    print("=== 已记录公司ID目录 ===")
    for cid, company in TRACKER.items():
        print(f"{company.company_id}| total jobs: {len(company.jobs)}")

STATUS_LIST = ["待投递", "已投递", "准备面试", "收到Offer", "被拒绝"]

def print_global_status(TRACKER):
    status_count = {s: 0 for s in STATUS_LIST}
    unknown_count = 0
    research_comp = 0

    for cid, company in TRACKER.items():
        if not company.jobs:
            continue

        research_comp += 1
        print(f"=== {company.company_id} ===")
        company.show_jobs(verbose=False)

        # ✅ 在这里做计数
        for job in company.jobs:
            s = (job.status.current_status or "").strip()
            if s in status_count:
                status_count[s] += 1
            else:
                unknown_count += 1
        print("")

    print("\n=== 总计 ===")
    print(f"总公司数: {len(TRACKER)}, 研究中公司数: {research_comp}")
    print(
        f"待投递: {status_count['待投递']}, "
        f"已投递: {status_count['已投递']}, "
        f"准备面试: {status_count['准备面试']}, "
        f"收到Offer: {status_count['收到Offer']}, "
        f"被拒绝: {status_count['被拒绝']}"
    )

    if unknown_count:
        print(f"⚠️ 未识别状态数量: {unknown_count}（检查 current_status 拼写/空格）")
