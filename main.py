from interface import ask_str,ask_date,ask_bool,ask_int,ask_choice,ask_str_strict
from typing import Dict
from pathlib import Path
from interface import ask_str, ask_choice, ask_bool
from skeleton import Job, Company, normalize_key, ApplyStatus, Eval
from Tracker_Helper import init_companies, data_fetch_map, data_fetch_all, print_global_status, company_id, save_data
from datetime import date, datetime
from comp_list import CompanyDF

def main_page():
    while True:
        print("欢迎来到Kevin的求职数据录入主界面")
        print("建议提前查看 日程安排助手 掌握求职轻重缓急以及公司名字")
        choice = ["录入新的岗位","查看/更新岗位信息","统计","投递小帮手","求职信息库","公司名单","结束今天的求职"]
        x = ask_choice("主菜单", choice)
        if (x == 0):
            new_job()
            continue
        if (x == 1):
            comp_insp_list()
            continue
        if (x == 2):
            continue
        if (x == 3):
            continue
        if (x == 4):
            continue
        if (x == 5):
            continue
        if (x == 6):
            return

def quit_str(A):
    if (A == "quit"): return 1
    return 0

#录入新的岗位
def new_job():
    print("录入新的岗位，在任意位置输入quit返回上一页")
    coMpany_name = ask_str_strict("公司名")
    if quit_str(coMpany_name): return
    roLe = ask_str_strict("岗位名字")
    if quit_str(roLe): return
    loCation = ask_str("岗位地点")
    if quit_str(loCation): return
    seAson = ask_str("岗位时间","2026 Summer")
    if quit_str(seAson): return
    liNk = ask_str_strict("链接")
    if quit_str(liNk): return
    trAck= ask_str("岗位赛道","私募基金")
    if quit_str(trAck): return
    stArred= ask_bool("是否为心仪岗位(y/n)")
    if quit_str(stArred): return
    maTched_skills= ask_str("匹配技能，用英文逗号分离")
    if quit_str(maTched_skills): return
    unMatched_skills = ask_str("待学习技能，用英文逗号分离")
    if quit_str(unMatched_skills): return
    noTes = ask_str("备注，用英文 | 分离")
    if quit_str(noTes): return

    x = Job(
        role=roLe,
        location=loCation,
        season=seAson,
        company_name=coMpany_name,
        company_id=normalize_key(coMpany_name),
        link=liNk,
        track=trAck,  # 你原来写 Quant_research 也行；建议统一用 Quant_Research 方便统计
        starred=stArred,
        evaluation=Eval(
            matched_skills=[s.strip() for s in maTched_skills.split(",") if s.strip()] if maTched_skills else [] ,
            unmatched_skills=[s.strip() for s in unMatched_skills.split(",") if s.strip()] if unMatched_skills else []
        ),
        notes=[s.strip() for s in noTes.split("|") if s.strip()] if noTes else []
    )

    Tracker = data_fetch_map([normalize_key(coMpany_name)])
    Tracker[normalize_key(coMpany_name)].add_job(x)
    save_data(Tracker)

#公司名单
def comp_insp_list():
    print("公司名单")

    company_df = CompanyDF()
    try:
        company_df.load_csv()
    except FileNotFoundError:
        print("目前还没有公司名单文件")
        return

    trait_list = company_df.df.columns[1:].tolist()

    if not trait_list:
        print("目前没有可浏览的公司标签")
        return

    x = ask_choice("请输入想浏览的公司名单", trait_list)
    selected_trait = trait_list[x]

    company_list = company_df.show_list(selected_trait)

    if not company_list:
        print(f"{selected_trait} 下面暂时没有公司")
        return

    tracker = data_fetch_map(company_list)

    print(f"{selected_trait} 的全局求职信息")
    print_global_status(tracker)

    action_list = ["更新岗位信息", "quit"]
    x = ask_choice("", action_list)
    if x == 1:
        return

    update_job(tracker, company_list)


def update_job(TRACKER:Dict[str, Company],comp_list):
    company_idx = ask_choice("请选择具体公司",comp_list)
    company_id = comp_list[company_idx]

    TRACKER[company_id].show_jobs(verbose=True)

    if len(TRACKER[company_id].jobs) == 0:
        print("这个公司目前没有岗位记录")
        return

    job_idx = ask_choice(
        "请选择具体岗位index(位置从0开始)",
        list(range(0, len(TRACKER[company_id].jobs)))
    )

    job = TRACKER[company_id].jobs[job_idx-1]
    actions = ["更新状态", "添加信息(eval和note)", "删除", "quit"]

    while True:
        action_idx = ask_choice("", actions)

        if action_idx == 0:
            status_list = ["待投递", "已投递", "准备面试", "收到Offer", "被拒绝"]
            status_idx = ask_choice("请选择新状态",status_list)
            TRACKER[job.company_id].update_job_info(job.role, status_list[status_idx-1])
            print("状态已更新")
            continue

        if action_idx == 1:
            note1 = ask_str("new note:")
            match_s = ask_str("new match skill")
            unmatch_s = ask_str("new unmatch skill")
            
            evaluation=Eval(
                matched_skills=[s.strip() for s in match_s.split(",") if s.strip()] if match_s else [] ,
                unmatched_skills=[s.strip() for s in unmatch_s.split(",") if s.strip()] if unmatch_s else []
            )
            TRACKER[job.company_id].update_job_info(job.role, new_note=note1,new_eval=evaluation)
            print("信息已更新")
            continue

        if action_idx == 2:
            y = TRACKER[job.company_id].delete_job_by_index(job_idx-1)
            print(f"删除状态：{y}")
            continue

        if action_idx == 3:
            return


def job_ins_terminal():
    print("岗位信息列表 - 建议提前查询公司名单")

main_page()