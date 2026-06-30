import sys
from datetime import datetime
from pathlib import Path

import requests
from bs4 import BeautifulSoup

# 把项目根目录加入模块搜索路径，后续如果要导入 app 目录下的代码会更方便
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

# 你的后端接口地址，爬虫最后会把数据 POST 到这里
API_URL = "http://localhost:18080/jobs"
# 采集日志接口
LOG_API_URL = "http://localhost:18080/crawl-logs"
# 当前采集源标识，会写入 crawl_logs 的 source 字段
SOURCE = "quotes.toscrape.com"

class JobCrawler:
    def __init__(self, target_url: str):
        # 当前要抓取的页面地址
        self.target_url = target_url

        # 请求头，主要是伪装成浏览器，避免有些网站直接拦掉默认 Python 请求
        self.headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            )
        }

        # 下面几个字段用于统计本次采集结果
        self.total_pages = 0
        self.total_records = 0
        self.success_count = 0
        self.failed_count = 0
        # 当前这次采集对应的日志 ID，创建日志后会赋值
        self.log_id = None
    def fetch(self) -> str | None:
        """抓取当前页面 HTML。"""
        try:
            print(f"[*] 正在抓取: {self.target_url}")
            response = requests.get(self.target_url, headers=self.headers, timeout=10)
            response.raise_for_status()
            return response.text
        except requests.RequestException as exc:
            print(f"[!] 请求失败: {exc}")
            return None

    def parse(self, html: str) -> list[dict]:
        """解析当前页面，把网页内容映射成项目需要的岗位字段。"""
        # 把原始 HTML 变成可查找标签的对象
        soup = BeautifulSoup(html, "html.parser")

        # 当前练习站点里，每条内容都在 <div class="quote"> 里
        items = soup.find_all("div", class_="quote")

        parsed_data: list[dict] = []
        for item in items:
            # 在当前这条记录内部查找文本和作者
            text_tag = item.find("span", class_="text")
            author_tag = item.find("small", class_="author")

            # 如果标签缺失，直接跳过，避免 None.get_text() 报错
            if not text_tag or not author_tag:
                print("  [-] 跳过一条记录: 缺少 text 或 author 标签")
                continue

            # 提取纯文本
            text = text_tag.get_text(strip=True)
            author = author_tag.get_text(strip=True)

            # 文本为空也没有保存价值，直接跳过
            if not text:
                print("  [-] 跳过一条记录: 文本内容为空")
                continue

            # 这里是在做字段映射：
            # 把练习网站的数据，转换成你项目后端 /jobs 接口认识的字段
            data = {
                "title": text[:50],
                "company": author or "Unknown",
                "city": "未知",
                "description": text,
                "source_url": self.target_url,
            }
            parsed_data.append(data)

        return parsed_data

    def get_next_page_url(self, html: str) -> str | None:
        """从当前页面中找出下一页地址，没有下一页就返回 None。"""
        soup = BeautifulSoup(html, "html.parser")

        # quotes.toscrape.com 的下一页按钮结构是 <li class="next"><a href="...">
        next_li = soup.find("li", class_="next")
        if not next_li:
            return None

        next_link = next_li.find("a")
        if not next_link or not next_link.get("href"):
            return None

        next_url = next_link["href"]

        # 把相对路径和当前页面地址拼成完整 URL
        return requests.compat.urljoin(self.target_url, next_url)

    def save_to_db(self, job_data: dict) -> None:
        """把一条解析好的数据发送到你的后端接口。"""
        try:
            response = requests.post(API_URL, json=job_data, timeout=5)
            response.raise_for_status()
            self.success_count += 1
            print(f"  [+] 入库成功: {job_data['title']}")
        except requests.RequestException as exc:
            self.failed_count += 1
            print(f"  [!] 入库失败: {job_data['title']} - {exc}")
    def create_log(self) -> None:
        """采集开始前，先创建一条 crawl_log，记录这次任务。"""
        try:
            payload={
                "source": SOURCE,
                "status": "running",               
            }
            response = requests.post(LOG_API_URL, json=payload, timeout=5)
            response.raise_for_status()
            data = response.json()
            # 保存日志 ID，后面结束日志时会用到
            self.log_id = data.get("id")
            print(f"[*] 创建采集日志成功，ID={self.log_id}")
        except requests.RequestException as exc:
            print(f"[!] 创建采集日志失败: {exc}")
    def finish_log(self) -> None:
        """采集结束后，回写统计结果到 crawl_logs。"""
        if not self.log_id:
            return
        try:
            payload={
                "end_time": datetime.utcnow().isoformat() + "Z",
                "total_pages": self.total_pages,
                "total_records": self.total_records,
                "success_count": self.success_count,
                "failed_count": self.failed_count,
                "status": "finished",
            }
            url = f"{LOG_API_URL}/{self.log_id}/finish"
            response = requests.post(url, json=payload, timeout=5)
            response.raise_for_status()
            print(f"[*] 更新采集日志完成，ID={self.log_id}")
        except requests.RequestException as exc:
            print(f"[!] 更新采集日志失败: {exc}")


    def run(self) -> None:
        """整个爬虫主流程：创建日志 -> 抓当前页 -> 解析 -> 入库 -> 找下一页 -> 结束日志。"""
        self.create_log()

        try:
            current_url = self.target_url

            while current_url:
                self.target_url = current_url
                html = self.fetch()
                if not html:
                    break

                self.total_pages += 1
                jobs = self.parse(html)
                self.total_records += len(jobs)
                print(f"[*] 第 {self.total_pages} 页解析到 {len(jobs)} 条记录")

                for job in jobs:
                    self.save_to_db(job)

                current_url = self.get_next_page_url(html)
        finally:
            self.finish_log()

        print("\n[*] 采集完成")
        print(f"[*] 总页数: {self.total_pages}")
        print(f"[*] 总记录数: {self.total_records}")
        print(f"[*] 成功入库: {self.success_count}")
        print(f"[*] 入库失败: {self.failed_count}")

if __name__ == "__main__":
    crawler = JobCrawler("http://quotes.toscrape.com/")
    crawler.run()
