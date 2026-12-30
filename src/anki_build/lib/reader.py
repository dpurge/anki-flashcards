import csv
import hashlib
import yaml

# from aqt.utils import showInfo

# from .vendor import load_yaml, SafeYamlLoader

from .format import format_text, format_markdown

def read_csv(filename):
    with filename.open(encoding="utf-8") as f:
        data = list(csv.DictReader(filter(lambda row: row[0]!='#', f), delimiter='\t', restval=''))
    return data

def read_yaml(filename):
    with filename.open(encoding="utf-8") as f:
        data = yaml.load(f, Loader=yaml.SafeLoader)
    return data

reader = {
    '.csv': read_csv,
    '.yml': read_yaml
}

format = {
    'text': format_text,
    'markdown': format_markdown
}

def read_records(data, field_type):
    for i in data:
        f = i['filename']
        t = i['tags']
        ext = f.suffix
        if not ext in reader:
            print(f'File extension "{ext}" not supported: {f}')
            continue
        for r in reader[ext](f):
            for k in r:
                if not k in field_type:
                    print(f'Unexpected field "{k}" in file: {f}')
                elif not field_type[k] in format:
                    print(f'Unsupported format "{field_type[k]}" for field "{k}" in file: {f}')
            yield r,t

def render_record(r, field_type, field_template):
    for k in r:
        if k in field_type and field_type[k] in format:
            r[k] = format[field_type[k]](r[k])
            r[k] = field_template[k].substitute(r)
    return r
