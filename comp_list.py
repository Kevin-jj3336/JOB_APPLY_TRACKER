import pandas as pd

class CompanyDF:

    def __init__(self):
        self.df = pd.DataFrame(columns=["company"])

    def add_column(self, trait: str):
        if trait not in self.df.columns:
            self.df[trait] = 0

    def add_company(self, companies: str | list[str], trait: str | None = None):
        if isinstance(companies, str):
            companies = [companies]

        if trait is not None and trait not in self.df.columns:
            self.df[trait] = 0

        for company in companies:
            if company in self.df["company"].values:
                if trait is not None:
                    self.df.loc[self.df["company"] == company, trait] = 1
                continue

            row = {"company": company}
            for col in self.df.columns:
                if col != "company":
                    row[col] = 0

            if trait is not None:
                row[trait] = 1

            new_row = pd.DataFrame([row])
            self.df = pd.concat([self.df, new_row], ignore_index=True)

    def edit_company(self, company: str, trait: str | None = None, indicate: int = 0):
        if trait is None:
            return

        if trait not in self.df.columns:
            self.df[trait] = 0

        if company not in self.df["company"].values:
            self.add_company(company)

        self.df.loc[self.df["company"] == company, trait] = indicate

    def show_list(self, traits: str | list[str]):
        if isinstance(traits, str):
            traits = [traits]

        mask = pd.Series(True, index=self.df.index)

        for trait in traits:
            if trait in self.df.columns:
                mask &= self.df[trait] == 1
            else:
                return []

        return self.df.loc[mask, "company"].tolist()

    def save_csv(self, path: str = "./data/company_list.csv"):
        self.df.to_csv(path, index=False, encoding="utf-8-sig")

    def load_csv(self, path: str = "./data/company_list.csv"):
        self.df = pd.read_csv(path)

A = CompanyDF()

A.add_column("Chengdu")
A.add_column("array_1")
A.add_column("array_2")
A.add_column("array_3")
A.add_column("array_4")

list1 = ["黑翼资产"]
A.add_company(list1, "Chengdu")

list1 = [
    "幻方量化", "九坤投资", "明汯投资", "宽德", "世纪前沿资产", "黑翼资产", "鸣石基金", "启林投资"
]
A.add_company(list1, "array_1")

list1 = [
    "灵均投资", "衍复投资", "量派", "量派投资", "平方和投资", "致诚卓远", "龙旗科技", "瑞天投资", "思勰投资", "通怡投资"
]
A.add_company(list1, "array_2")

list1 = [
    "诚奇基金", "金戈量锐", "千象", "千象资产", "信宏天禾", "因诺资产", "蒙玺投资", "念空念觉",
    "正定私募", "卓识基金", "倍漾量化", "超量子基金", "大道投资", "赫富投资", "凯读投资",
    "宽投资产", "扭达投资", "艾方资产", "半鞅投资", "呈瑞投资", "德贝基金", "国恩资本",
    "涵德投资", "合骥投资", "宏锡基金", "坤望基金", "量道投资", "量魁私募", "洛书投资",
    "千衍基金", "乾象投资", "微观博易", "稳博投资", "展弘投资", "正瀛资产", "鸣熙资本",
    "千惠资本", "千朔投资", "申毅投资", "思晔投资", "天算量化", "托特投资", "象限资产",
    "优美利资产", "远和资产", "悦海盈和", "云起量化", "子午投资", "blackwater中国",
    "茂源量化", "天演资本", "进化论资产", "顽岩资产", "博普"
]
A.add_company(list1, "array_3")

A.save_csv()