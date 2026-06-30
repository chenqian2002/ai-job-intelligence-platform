import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from bs4 import BeautifulSoup
import requests

API_URL = "http://localhost:18080/jobs"

# 要采集的 URL 列表
URLS = [
    # 把你想采集的网页地址填在这里
    # 例如: "https://某招聘网站/python岗位",
    "https://careers.tencent.com/search.html?keyword=python"
]
def fetch_html(url: str) -> str:
    """发送 HTTP 请求获取网页 HTML"""
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }
    response = requests.get(url, headers=headers, timeout=15)
    response.raise_for_status()
    response.encoding = response.apparent_encoding  # 自动识别编码
    return response.text

def parse_jobs(html: str) -> list[dict]:
    """解析 HTML，提取岗位数据"""
    soup = BeautifulSoup(html, "html.parser")
    job_cards = soup.find_all("div", class_="job-card")  # 根据实际网页修改选择器

    jobs = []
    for card in job_cards:
        title = card.find("div", class_="job-title")
        company = card.find("div", class_="company-name")
        info = card.find("div", class_="job-info")
        salary = card.find("div", class_="salary")
        desc = card.find("div", class_="job-desc")
        link = card.find("a", class_="job-link")

        if not title or not company:
            continue

        title_text = title.get_text(strip=True)
        company_text = company.get_text(strip=True)
        info_text = info.get_text(strip=True) if info else ""
        salary_text = salary.get_text(strip=True) if salary else ""
        desc_text = desc.get_text(strip=True) if desc else ""
        link_href = link["href"] if link else ""

        parts = [p.strip() for p in info_text.split("|")]
        city = parts[0].split("·")[0] if parts else ""
        experience = parts[1] if len(parts) > 1 else ""
        education = parts[2] if len(parts) > 2 else ""

        jobs.append({
            "title": title_text,
            "company": company_text,
            "city": city,
            "salary": salary_text,
            "experience": experience,
            "education": education,
            "source_url": link_href,
            "description": desc_text,
        })

    return jobs

def save_job(job: dict) -> dict:
    """调用 API 保存岗位"""
    response = requests.post(API_URL, json=job, timeout=10)
    response.raise_for_status()
    return response.json()

def main():
    if not URLS:
        print("没有配置采集 URL，请在 URLS 列表里添加要采集的网页地址")
        print("同时需要根据目标网页修改 parse_jobs() 里的 CSS 选择器")
        return

    total = 0
    success = 0
    duplicate = 0
    failed = 0

    for url in URLS:
        print(f"采集: {url}")
        try:
            html = fetch_html(url)
        except Exception as e:
            print(f"  请求失败: {e}")
            failed += 1
            continue

        jobs = parse_jobs(html)
        total += len(jobs)
        print(f"  解析到 {len(jobs)} 条岗位")

        for job in jobs:
            try:
                result = save_job(job)
                if result.get("id"):
                    success += 1
                    print(f"  新增: {job['title']} - {job['company']}")
                else:
                    duplicate += 1
                    print(f"  重复: {job['title']}")
            except Exception as e:
                failed += 1
                print(f"  失败: {job['title']} - {e}")

    print(f"\n采集完成: 共{total} 新增{success} 重复{duplicate} 失败{failed}")

if __name__ == "__main__":
    main()