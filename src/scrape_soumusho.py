from urllib.request import urlopen
from urllib.parse import urljoin
from bs4 import BeautifulSoup
import re

soumu_root_url = ("https://www.soumu.go.jp")


def get_links(page_url, pages=set(), link_text=""):
    new_page_url = urljoin(soumu_root_url,  f"{page_url}")
    print("*" * 20)
    print(new_page_url)
    html = urlopen(new_page_url)
    bs = BeautifulSoup(html, "html.parser")
    try:
        print("H1:", bs.h1.get_text())
    except AttributeError:
        print('Something went wrong. Continuing')
    xls_regex = re.compile(r'.*main_content/.*\.xls')
    xls_list = []
    for link in bs.find_all('a', href=xls_regex):
        if 'href' in link.attrs:
            if link.attrs['href'] not in pages:
                new_xls = link.attrs['href']
                print("-" * 20)
                print(link_text, link.get_text())
                print(new_xls)
                xls_list.append(("/".join([link_text, link.get_text()]),
                                 new_xls))
    print(f"Fetched xls in {link_text}: ", xls_list)
    href_regex = re.compile(r'.*/shugiin.*')
    for link in bs.find_all('a', href=href_regex):
        if 'href' in link.attrs:
            if link.attrs['href'] not in pages:
                new_page = link.attrs['href']
                print("-" * 20)
                print(link.get_text())
                print(new_page)
                pages.add(new_page)
                xls_list += get_links(new_page, pages=pages,
                                      link_text="/".join([link_text,
                                                          link.get_text()]))
    print("returning: ", xls_list)
    return xls_list


get_links('senkyo/senkyo_s/data/shugiin/ichiran.html')
