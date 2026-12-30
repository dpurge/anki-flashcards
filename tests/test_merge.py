from anki_build.lib.merge import merge_records, merge_values

INDEX = ['Phrase', 'Grammar', 'Transcription']
MERGE = ['Translation', 'Notes']


def rec(phrase, translation, transcription='', notes='', grammar=''):
    return ({'Phrase': phrase, 'Grammar': grammar, 'Transcription': transcription,
             'Translation': translation, 'Notes': notes}, ['t'])


def test_merge_values_skips_case_only_difference_and_keeps_first_spelling():
    assert merge_values('Book; pen', 'book; Pen; desk') == 'Book; pen; desk'


def test_merge_values_handles_empty_sides():
    assert merge_values('', 'a') == 'a'
    assert merge_values('a', '') == 'a'
    assert merge_values('', '') == ''


def test_same_key_is_merged_with_translations_and_notes():
    out = merge_records([rec('x', 'a', notes='n1'), rec('x', 'A; b', notes='n2')], INDEX, MERGE)
    assert len(out) == 1
    assert out[0][0]['Translation'] == 'a; b'
    assert out[0][0]['Notes'] == 'n1; n2'


def test_different_transcription_is_not_merged():
    out = merge_records([rec('x', 'a', 'k1'), rec('x', 'b', 'k2')], INDEX, MERGE)
    assert [r['Translation'] for r, _ in out] == ['a', 'b']


def test_key_is_case_sensitive():
    out = merge_records([rec('Der', 'a'), rec('der', 'b')], INDEX, MERGE)
    assert len(out) == 2


def test_order_is_first_seen_and_other_fields_keep_first_non_empty_value():
    first = rec('x', 'a')
    second = rec('y', 'b')
    third = rec('x', 'c')
    third[0]['Grammar'] = 'noun'
    out = merge_records([first, second, third], ['Phrase'], ['Translation'])
    assert [r['Phrase'] for r, _ in out] == ['x', 'y']
    assert out[0][0]['Grammar'] == 'noun'
    assert out[0][0]['Translation'] == 'a; c'


def test_tags_are_united_without_repeats():
    out = merge_records([({'Phrase': 'x'}, ['a', 'b']), ({'Phrase': 'x'}, ['b', 'c'])], ['Phrase'], [])
    assert out[0][1] == ['a', 'b', 'c']
