from urllib.request import urlopen
from urllib.parse import urljoin
from bs4 import BeautifulSoup
import re
import json

import click

soumu_root_url = ("https://www.soumu.go.jp")


def get_links(
        page_url,
        election_type,
        pages=set(),
        link_text=(),
        depth=1,
        max_depth=None,
):
    return_obj = {}
    new_page_url = urljoin(soumu_root_url, f"{page_url}")
    print("*" * 10, f"DEPTH={depth}", "*" * 10)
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
                print("-" * 10, "XLS", "-" * 10)
                # print(link_text, link.get_text())
                print(new_xls)
                xls_list.append(
                    (link.get_text(), urljoin(soumu_root_url, new_xls)))
    # print(f"Fetched xls in {link_text}: ", xls_list)
    return_obj["xls_list"] = dict(xls_list)
    href_regex = re.compile(f'.*/{election_type}.*')
    string_regex = re.compile(r'[^もどる]')
    for link in bs.find_all('a', href=href_regex, string=string_regex):
        if 'href' in link.attrs:
            if link.attrs['href'] not in pages:
                new_page = link.attrs['href']
                print("-" * 10, "HREF", "-" * 10)
                print(link)
                print(new_page)
                pages.add(new_page)
                if max_depth and depth == max_depth:
                    return_obj[link.get_text()] = {}
                else:
                    return_obj[link.get_text()] = get_links(
                        new_page,
                        election_type,
                        pages=pages,
                        depth=depth + 1,
                        max_depth=max_depth,
                    )
                    # print("returning: ", xls_list)
    return return_obj


@click.group()
def cli():
    """
    """
    pass


@click.command()
@click.argument(
    'election_type',
    type=click.Choice(['shugiin', 'sangiin'], case_sensitive=True),
)
@click.option(
    "--max-depth",
    default=None,
)
@click.confirmation_option(prompt='Are you sure you want to execute?')
def map_xls(election_type, max_depth):
    """
    Args:
      type: 選挙の種類を指定します。
    """

    with open(f"outputs/{election_type}_xls.json", 'w') as xls_map_fp:
        json.dump(
            get_links(
                f'senkyo/senkyo_s/data/{election_type}/ichiran.html',
                election_type,
                max_depth=max_depth,
            ),
            xls_map_fp,
            ensure_ascii=False,
            indent=4,
        )


cli.add_command(map_xls)

if __name__ == '__main__':
    cli()
