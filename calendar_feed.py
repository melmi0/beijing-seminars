"""Build seminars.ics with Python 3.10+. Read an array of changes from stdin."""
import json
import re
import sys
from datetime import datetime, timezone, timedelta
from pathlib import Path
from urllib.parse import urlsplit

FILE = Path(__file__).with_name('seminars.ics')
BEIJING = timezone(timedelta(hours=8))
STAMP = '%Y%m%dT%H%M%SZ'
SUFFIX = '@melmi0.github.io'
HEADER = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Beijing Seminars//EN',
          'CALSCALE:GREGORIAN', 'X-WR-CALNAME:Beijing Seminars',
          'X-WR-TIMEZONE:Asia/Shanghai']
FIELDS = 'id start end title speaker series location summary language evidence url'.split()


def check(ok, message):
    if not ok:
        raise ValueError(message)


def fold(s):
    lines = ['']
    for ch in s:
        if len((lines[-1] + ch).encode()) > 75:
            lines.append(' ')
        lines[-1] += ch
    return '\r\n'.join(lines)


def escape(s):
    return re.sub(r'([\\,;])', r'\\\1', s)


def read():
    if not FILE.exists():
        return {}
    raw = FILE.read_bytes()
    check(b'\r\n' in raw and b'\n' not in raw.replace(b'\r\n', b''), 'Use CRLF')
    check(all(len(line) <= 75 for line in raw.splitlines()), 'Long line')
    lines = raw.decode().replace('\r\n ', '').split('\r\n')
    check(lines[:len(HEADER)] == HEADER and lines[-2:] == ['END:VCALENDAR', ''], 'Bad calendar')
    events = {}
    it = iter(lines[len(HEADER):-2])
    for begin in it:
        check(begin == 'BEGIN:VEVENT', 'Bad VEVENT')
        props = {}
        for line in it:
            if line == 'END:VEVENT':
                break
            k, v = line.split(':', 1)
            check(k not in props, 'Duplicate field')
            props[k] = v
        else:
            raise ValueError('Unclosed event')
        uid = props['UID']
        check(uid.endswith(SUFFIX) and uid not in events, 'Bad or duplicate UID')
        check(props['DTSTART'] < props['DTEND'], 'Invalid time range')
        for k in ('DTSTART', 'DTEND', 'DTSTAMP', 'LAST-MODIFIED'):
            datetime.strptime(props[k], STAMP)
        check(props['STATUS'] in ('CONFIRMED', 'CANCELLED'), 'Bad status')
        check(props['X-ENGLISH'] in ('confirmed', 'likely'), 'Language missing')
        check(props['URL'].startswith('https://'), 'Missing URL')
        events[uid] = props
    return events


def event(data, old, now):
    if data.get('cancel') is True:
        check(old and set(data) == {'id', 'cancel'}, 'Unknown cancellation')
        result = {**old, 'STATUS': 'CANCELLED'}
    else:
        check(set(data) == set(FIELDS), 'Expected fields ' + str(FIELDS))
        check(all(isinstance(v, str) and v.strip() and v.isprintable() for v in data.values()), 'Bad text')
        check(data['language'] in ('confirmed', 'likely'), 'Check spoken language')
        u = urlsplit(data['url'])
        check(u.scheme == 'https' and u.hostname and not u.username and ' ' not in data['url'], 'Bad link')
        def utc(k):
            t = datetime.strptime(data[k], '%Y-%m-%d %H:%M').replace(tzinfo=BEIJING)
            return t.astimezone(timezone.utc).strftime(STAMP)
        label = 'English confirmed' if data['language'] == 'confirmed' else 'Very likely English'
        result = {
            'UID': data['id'] + SUFFIX, 'DTSTART': utc('start'), 'DTEND': utc('end'),
            'SUMMARY': escape(data['speaker'].split(' (')[0] + ' — ' + data['title']),
            'LOCATION': escape(data['location']), 'STATUS': 'CONFIRMED', 'TRANSP': 'TRANSPARENT',
            'X-TITLE': escape(data['title']), 'X-SPEAKER': escape(data['speaker']),
            'X-SERIES': escape(data['series']), 'X-ENGLISH': data['language'],
            'DESCRIPTION': r'\n\n'.join(map(escape, (data['series'], data['speaker'], data['summary'],
                                                     label + ' — ' + data['evidence'], data['url']))),
            'URL': data['url']}
        check(result['DTSTART'] < result['DTEND'], 'Invalid time range')
        check(len(result['DESCRIPTION']) <= 1800, 'Use a short summary')
    if old and all(old.get(k) == v for k, v in result.items()):
        return old
    result.update({'SEQUENCE': str(int(old.get('SEQUENCE', '-1')) + 1),
                   'DTSTAMP': now, 'LAST-MODIFIED': now})
    return result


def main():
    events = read()
    if sys.argv[1:] == ['--check']:
        print(len(events), 'events validated')
        return
    changes = json.load(sys.stdin)
    check(isinstance(changes, list), 'Expected an array')
    now = datetime.now(timezone.utc).strftime(STAMP)
    seen = set()
    for data in changes:
        uid = data['id'] + SUFFIX
        check(re.fullmatch('[a-z0-9-]{1,80}', data['id']) and uid not in seen, 'Invalid or repeated id')
        seen.add(uid)
        events[uid] = event(data, events.get(uid, {}), now)
    lines = HEADER.copy()
    for e in sorted(events.values(), key=lambda x: (x['DTSTART'], x['UID'])):
        lines += ['BEGIN:VEVENT', *(k + ':' + v for k, v in e.items()), 'END:VEVENT']
    lines.append('END:VCALENDAR')
    FILE.write_bytes(('\r\n'.join(map(fold, lines)) + '\r\n').encode())
    print(len(events), 'events written')


if __name__ == '__main__':
    main()
