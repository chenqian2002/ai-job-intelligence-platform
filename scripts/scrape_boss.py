import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from bs4 import BeautifulSoup
import requests
API_URL = "http://localhost:18080/jobs"
html_path=Path(__file__).parent / "boss_sample.html"
with open(html_path,"r",encoding="utf-8") as f:
    html=f.read()

soup=BeautifulSoup(html,"html.parser")

job_cards=soup.find_all("div",class_="job-card")
print(f"找到{len(job_cards)}条岗位信息")

for card in job_cards:
    title=card.find("div",class_="job-title").get_text(strip=True)
    company=card.find("div",class_="company-name").get_text(strip=True)
    info = card.find("div", class_="job-info").get_text(strip=True)
    salary = card.find("div", class_="salary").get_text(strip=True)
    description = card.find("div", class_="job-desc").get_text(strip=True)
    link=card.find("a",class_="job-link")["href"]
    # 从 job-info 里拆分城市和经验
    # 格式是 "北京·朝阳区 | 3-5年 | 本科"
    #对 info.split("|") 得到的每一个元素执行 strip()，最后得到一个新的列表。
    parts=[p.strip() for p in info.split("|")]
    city=parts[0].split("·")[0] if parts else "" # 北京
    experience=parts[1] if len(parts)>1 else "" # 3-5年
    education=parts[2] if len(parts)>2 else "" # 本科

     # 组装成 API 需要的数据格式
    job_data = {
        "title": title,
        "company": company,
        "city": city,
        "salary": salary,
        "experience": experience,
        "education": education,
        "source_url": link,
        "description": description,
    }
    print(f"采集: {title} - {company} - {city}")

     # 调用 API 入库
    try:
        response=requests.post(API_URL,json=job_data ,timeout=10)
        response.raise_for_status()  # 如果响应状态码不是 200，会抛出异常
        result=response.json()
        print(f"  成功 ID={result['id']}")
    except Exception as e:
        print(f"  失败: {e}")
print("采集完成")