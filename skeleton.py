from __future__ import annotations

import json
import re
import unicodedata
from dataclasses import dataclass, field, asdict
from datetime import date, datetime
from typing import Optional, List, Dict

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

# ===== Global config =====
PROJECTS_Init_Date = date(2026, 2, 27)

# ===== Date helpers =====
def days_since(x: Optional[date]) -> Optional[int]:
    if x is None:
        return None
    return (date.today() - x).days

def parse_date(x) -> Optional[date]:
    """
    Accepts:
      - None / "" -> None
      - date -> date
      - "YYYY-MM-DD" -> date
    """
    if x is None or x == "":
        return None
    if isinstance(x, date):
        return x
    return datetime.strptime(x, "%Y-%m-%d").date()

def json_default(obj):
    """json.dump(default=...) helper to serialize date objects."""
    if isinstance(obj, date):
        return obj.isoformat()
    raise TypeError(f"Type {type(obj)} not serializable")

# ===== Text normalization =====
def normalize_key(s: str) -> str:
    if not s:
        return ""
    s = unicodedata.normalize("NFKC", s)   # 全角→半角等兼容归一
    s = s.strip()
    s = re.sub(r"\s+", " ", s)
    s = re.sub(r"[^\u4e00-\u9fffA-Za-z0-9 ]+", "", s)
    return s.lower()



# ===== 三级Class：投递状态 =====
@dataclass
class ApplyStatus:
    apply_date: Optional[date] = None
    current_status: str = "待投递"  # 待投递 / 已投递 / 准备面试 / 收到Offer / 被拒绝
    interview_date: Optional[date] = None
    last_update: Optional[date] = field(default_factory=lambda: PROJECTS_Init_Date) 
    need_follow_up: bool = False

    def update(self, new_status: str, interview_d: Optional[date]) -> None:
        """更新状态 + 自动写 last_update；必要时自动填关键日期"""
        today = date.today()
        self.current_status = new_status
        self.last_update = today

        if(new_status == "准备面试"):
            if (interview_d == None):
                print("录入失败，面试时间未提供，格式为 update(“准备面试”, “面试时间”)")
            self.interview_date = interview_d

        # 可选：自动填日期（非常实用）
        if new_status == "已投递" and self.apply_date is None:
            self.apply_date = today

# ===== 三级Class：技能匹配 =====
@dataclass
class Eval:
    matched_skills: List[str] = field(default_factory=list)
    unmatched_skills: List[str] = field(default_factory=list)



# ===== 二级Class：岗位 =====
@dataclass
class Job:
    role: str
    location: str
    season: Optional[str] = None

    company_id: str = ""        # normalize_key(company_name)
    company_name: str = ""      # 展示用原名

    link: Optional[str] = None
    track: Optional[str] = None

    starred: bool = False       # ⭐重点岗位

    status: ApplyStatus = field(default_factory=ApplyStatus)
    evaluation: Eval = field(default_factory=Eval)
    notes: List[str] = field(default_factory=list)

    @property
    def job_id(self) -> str:
        """唯一主键：公司 + 岗位 + 城市 + 季节"""
        return "_".join(filter(None, [
            normalize_key(self.company_id),
            normalize_key(self.role),
            normalize_key(self.location),
            normalize_key(self.season or ""),
        ]))

    def days_since_update(self) -> int:
        """默认从项目开始日算起，永远返回 int"""
        return days_since(self.status.last_update) or 0

    def pretty(self, indent: int = 0) -> str:
        pad = " " * indent
        def fmt_date(d):
            return d.isoformat() if d else "None"

        notes = self.notes or []
        notes_block = "\n".join([f"{pad}    - {n}" for n in notes]) if notes else f"{pad}    (none)"

        star = "⭐" if self.starred else ""

        return (
            f"{pad}Job({star}\n"
            f"{pad}  id: {self.job_id}\n"
            f"{pad}  company: {self.company_name!r} (id={self.company_id!r})\n"
            f"{pad}  role: {self.role!r}\n"
            f"{pad}  location: {self.location!r}\n"
            f"{pad}  season: {self.season!r}\n"
            f"{pad}  track: {self.track!r}\n"
            f"{pad}  link: {self.link!r}\n"
            f"{pad}  status: {self.status.current_status}\n"
            f"{pad}  apply_date: {fmt_date(self.status.apply_date)}\n"
            f"{pad}  interview_date: {fmt_date(self.status.interview_date)}\n"
            f"{pad}  last_update: {fmt_date(self.status.last_update)}\n"
            f"{pad}  need_follow_up: {self.status.need_follow_up}\n"
            f"{pad}  eval:\n"
            f"{pad}    matched: {self.evaluation.matched_skills!r}\n"
            f"{pad}    unmatched: {self.evaluation.unmatched_skills!r}\n"
            f"{pad}  notes:\n"
            f"{notes_block}\n"
            f"{pad})"
        )
    


# ===== 一级Class：公司 =====
@dataclass
class Company:
    name: str
    industry: Optional[str] = None
    jobs: List[Job] = field(default_factory=list)
    last_check_date: Optional[date] = field(default_factory=lambda: PROJECTS_Init_Date)

    @property
    def company_id(self) -> str:
        return normalize_key(self.name)

    def _show_duplicate(self, old: Job, new: Job) -> None:
        print(f"\n[重复岗位] job_id = {new.job_id}")
        print("---- OLD (已存在) ----")
        print(old.pretty(indent=2))
        print("---- NEW (新输入) ----")
        print(new.pretty(indent=2))

    def _attach_company(self, job: Job) -> None:
        """外键方案：给 job 填 company_id/company_name"""
        job.company_id = self.company_id
        job.company_name = self.name

    def add_job_merge(self, job: Job) -> str:
        """
        合并新增岗位到已有岗位：
        - 如果 job_id 已存在：将新岗位中的补充信息合并到旧岗位
        - 如果 job_id 不存在：直接新增
        返回岗位的 job_id
        """
        self._attach_company(job)

        existing = {j.job_id: j for j in self.jobs}
        old = existing.get(job.job_id)

        if old is None:
            self.jobs.append(job)
            self.last_check_date = date.today()
            return job.job_id

        self._show_duplicate(old, job)
        print("→ 执行合并：把新岗位中的补充信息合并到已有岗位")

        for n in job.notes:
            if n not in old.notes:
                old.notes.append(n)

        if job.link and not old.link:
            old.link = job.link
        if job.track and not old.track:
            old.track = job.track

        old.starred = old.starred or job.starred
        self.last_check_date = date.today()
        return job.job_id

    def add_job(self, job: Job) -> str:
        """
        新增岗位：
        - 如果 job_id 不重复：直接添加
        - 如果 job_id 重复：展示重复内容，并询问是否执行“合并”
        返回岗位的 job_id
        """
        self._attach_company(job)

        existing = {j.job_id: j for j in self.jobs}
        old = existing.get(job.job_id)

        if old is None:
            self.jobs.append(job)
            self.last_check_date = date.today()
            return job.job_id

        self._show_duplicate(old, job)
        print("发现重复岗位：当前不会直接新增。")
        ans = ask_bool("是否将新信息合并到已有岗位？(y/n)")

        if ans:
            return self.add_job_merge(job)

        print("已取消合并，原岗位保持不变。")
        self.last_check_date = date.today()
        return job.job_id


    def delete_job_by_index(self, idx: int, confirm: bool = True) -> bool:
        """
        按 jobs 列表序号删除（0-based）。
        """
        if idx < 0 or idx >= len(self.jobs):
            print(f"索引越界 idx={idx}，范围 0~{len(self.jobs)-1}")
            self.last_check_date = date.today()
            return False

        j = self.jobs[idx]
        if confirm:
            ans = input(f"确认删除 {j.job_id}? (y/n): ").strip().lower()
            if ans not in ("y", "yes"):
                print("取消删除")
                return False

        self.jobs.pop(idx)
        self.last_check_date = date.today()
        print(f"🗑️ 已删除岗位: {j.job_id}")
        return True

    def day_since_last_check(self) -> int:
        return days_since(self.last_check_date or PROJECTS_Init_Date) or 0

    def show_jobs(self, verbose: bool = False) -> None:
        print("days_since_last_lookup =", (date.today() - self.last_check_date).days if self.last_check_date else 0)
        if not verbose:
            print("-" * 60)
        for j in self.jobs:
            if verbose:
                print(j.pretty())
                print("-" * 60)
            else:
                star = "⭐" if j.starred else ""
                print(f"- {star}{j.job_id} | {j.status.current_status} | days_since_update={j.days_since_update()}")

    def update_job_info(
        self,
        job_id: str,
        new_status: str | None = None,
        new_note: str | None = None,
        new_eval: Eval | None = None
    ) -> bool:

        for j in self.jobs:
            if j.job_id == job_id:

                # 更新状态
                if new_status is not None:
                    j.status.update(new_status)

                # 更新备注
                if new_note:
                    if new_note not in j.notes:
                        j.notes.append(new_note)

                # 更新评估
                if new_eval is not None:
                    j.evaluation = new_eval

                self.last_check_date = date.today()
                return True

        print(f"未找到 job_id={job_id} 的岗位")
        self.last_check_date = date.today()  # 也算检查
        return False

    def find_jobs(self, status: Optional[str] = None, track: Optional[str] = None, starred: Optional[bool] = None) -> List[Job]:
        out = self.jobs
        if status is not None:
            out = [j for j in out if j.status.current_status == status]
        if track is not None:
            out = [j for j in out if j.track == track]
        if starred is not None:
            out = [j for j in out if j.starred == starred]
        return out

    def to_dict(self) -> dict:
        # 外键方案无循环引用，可以安全 asdict
        return asdict(self)

    def save_json(self, path: str) -> None:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(self.to_dict(), f, ensure_ascii=False, indent=2, default=json_default)

    @staticmethod
    def load_json(path: str) -> "Company":
        with open(path, "r", encoding="utf-8") as f:
            d = json.load(f)

        jobs: List[Job] = []
        for j in d.get("jobs", []):
            status_dict = j.get("status", {})
            eval_dict = j.get("evaluation", {})

            status = ApplyStatus(
                apply_date=parse_date(status_dict.get("apply_date")),
                current_status=status_dict.get("current_status", "没开始"),
                interview_date=parse_date(status_dict.get("interview_date")),
                last_update=parse_date(status_dict.get("last_update")) or PROJECTS_Init_Date,
                need_follow_up=bool(status_dict.get("need_follow_up", False)),
            )
            evaluation = Eval(**eval_dict)

            job_obj = Job(
                role=j["role"],
                location=j["location"],
                season=j.get("season"),
                company_id=j.get("company_id", ""),
                company_name=j.get("company_name", ""),
                link=j.get("link"),
                track=j.get("track"),
                starred=bool(j.get("starred", False)),
                status=status,
                evaluation=evaluation,
                notes=j.get("notes", []),
            )
            jobs.append(job_obj)

        return Company(
            name=d["name"],
            industry=d.get("industry"),
            jobs=jobs,
            last_check_date=parse_date(d.get("last_check_date")) or PROJECTS_Init_Date,
        )