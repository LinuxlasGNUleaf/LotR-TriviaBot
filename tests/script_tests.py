import re
import unittest


class ScriptTests(unittest.TestCase):
    # this regex finds paragraphs that have no header, i.e. no CAPITALIZED line in front of it.
    missing_speaker_regex = re.compile(r"\n\n\b[A-Z][a-z]+.*\b")

    file_location = '../assets/script.txt'

    def test_newlines(self):
        with open(self.file_location, 'r', encoding='utf-8') as f:
            lines = f.read().splitlines()
        matches = [
            f'{previous}\n{current}'
            for previous, current in zip(lines, lines[1:])
            if previous.strip() and current.strip().isupper() and not previous.strip().isupper()
        ]
        match_str = '\n'.join(matches)
        self.assertFalse(matches,
                         f'The following lines may be missing a blank separator:\n{match_str}')

    def test_speaker_lines(self):
        with open(self.file_location, 'r', encoding='utf-8') as f:
            matches = list(re.finditer(self.missing_speaker_regex, f.read()))
            match_str = '\n'.join(match[0] for match in matches)
            self.assertFalse(
                matches,
                f'The following matches for missing or misformatted speaker lines have been found:\n{match_str}')
