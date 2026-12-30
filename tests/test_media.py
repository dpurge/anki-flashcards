import json
import zipfile

import pytest

from anki_build.lib import AnkiPackage, AnkiProject


def write(path, text='x'):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding='utf-8')


@pytest.fixture
def project_dir(tmp_path):
    write(tmp_path / 'Phrase.txt', '${Phrase}')
    write(tmp_path / 'q.html', '{{Phrase}} <img src="_icon.svg">')
    write(tmp_path / 'a.html', '{{FrontSide}}')
    write(tmp_path / 'data.csv', 'Phrase\nhello [sound:one.mp3] <img src="pic.svg">\n')
    write(tmp_path / 'audio' / 'one.mp3')
    write(tmp_path / 'audio' / 'unused.mp3')
    write(tmp_path / 'video' / 'deep' / 'clip.mp4')
    write(tmp_path / 'image' / 'pic.svg')
    write(tmp_path / 'image' / '_icon.svg')
    return tmp_path


def write_project(directory, **media):
    lines = [
        'deck:\n  name: Test',
        'model:\n  name: Test\n  kind: normal\n'
        '  templates:\n    - name: T\n      qfmt: q.html\n      afmt: a.html\n'
        '  fields:\n    - name: Phrase\n      template: Phrase.txt\n      index: true',
        'data:\n  - filename: data.csv\n    tags: [t]',
    ]
    for kind, patterns in media.items():
        lines.append(f'{kind}: {json.dumps(patterns)}')
    project_file = directory / 'flashcard.yml'
    project_file.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    return AnkiProject(str(project_file))


def test_globs_are_relative_to_project_file_and_sorted_by_path(project_dir):
    project = write_project(project_dir, audio=['audio/*.mp3'], video=['video/**/*.mp4'], image=['image/*.svg'])
    names = [f.name for f in project.media_files()]
    assert names == ['one.mp3', 'unused.mp3', '_icon.svg', 'pic.svg', 'clip.mp4']


def test_no_media_declared_gives_no_files(project_dir):
    assert write_project(project_dir, audio=[], video=[], image=[]).media_files() == []
    assert write_project(project_dir).media_files() == []


def test_file_matched_twice_is_returned_once(project_dir):
    project = write_project(project_dir, audio=['audio/*.mp3', 'audio/one.mp3'])
    assert [f.name for f in project.media_files()] == ['one.mp3', 'unused.mp3']


def test_pattern_without_match_is_an_error(project_dir):
    with pytest.raises(Exception, match=r'No image file matches "image/\*\.png"'):
        write_project(project_dir, image=['image/*.png']).media_files()


def test_same_name_in_two_folders_is_an_error(project_dir):
    write(project_dir / 'audio' / 'more' / 'one.mp3')
    with pytest.raises(Exception, match='unique names'):
        write_project(project_dir, audio=['audio/**/*.mp3']).media_files()


def test_declared_media_used_by_cards_is_in_the_package(project_dir, tmp_path_factory):
    project = write_project(project_dir, audio=['audio/*.mp3'], video=['video/**/*.mp4'], image=['image/*.svg'])
    output = tmp_path_factory.mktemp('out') / 'test.apkg'
    with AnkiPackage() as package:
        package.load(project)
        package.save(str(output))

    with zipfile.ZipFile(output) as z:
        packaged = set(json.loads(z.read('media')).values())

    # one.mp3 and pic.svg are used in a note field, _icon.svg in a template;
    # unused.mp3 and clip.mp4 are not used by any card, so Anki leaves them out
    assert packaged == {'one.mp3', 'pic.svg', '_icon.svg'}
