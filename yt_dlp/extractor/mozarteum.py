import re

from yt_dlp.extractor.common import InfoExtractor
from yt_dlp.utils import int_or_none, str_or_none, traverse_obj


class MozarteumIE(InfoExtractor):
    _VALID_URL = (
        r'https?://(?:www\.)?kv\.mozarteum\.at(?P<lang>/[a-z]{2})?/work/(?P<display_id>[a-z\-]+)?(?P<id>\d+)',
        r'https?://(?:www\.)?dme\.mozarteum\.at/kv/app/source/opusDetailISM\.html\?(?:[^#]+&)?workID=(?P<id>\d+)',
    )

    _TESTS = [
        {
            'url': 'https://kv.mozarteum.at/en/work/eine-kleine-nachtmusik-6049',
            'info_dict': {
                'id': '6049',
                'display_id': 'eine-kleine-nachtmusik',
                'title': 'Eine kleine Nachtmusik [A Little Night Music] - Divertimento in G for strings (fragment)',
                'alt_title': 'A Little Night Music',
                'composers': ['Wolfgang Amadé Mozart'],
                'artists': ['Wolfgang Amadé Mozart'],
                'genres': ['Serenade Music (Serenade)', 'Serenade'],
            },
            'playlist_count': 4,
        },
        {
            'url': 'https://kv.mozarteum.at/de/work/menuetto-6052',
            'md5': 'a8ce1ab995048d16bbd6ecdb3a003966',
            'info_dict': {
                'id': '6052',
                'display_id': 'menuetto',
                'ext': 'mp3',
                'title': '4. Menuetto',
                'composers': ['Wolfgang Amadé Mozart'],
                'artists': ['Wolfgang Amadé Mozart'],
                'genres': ['Serenade Music (Serenade)', 'Serenade'],
                'track': '4. Menuetto',
                'track_number': 4,
                'track_id': '4',
            },
        },
        {
            'url': 'https://kv.mozarteum.at/de/work/die-zauberflote-7137?tab=structure',
            'info_dict': {
                'id': '7137',
                'display_id': 'die-zauberflote',
                'title': 'Die Zauberflöte - Singspiel („Große Oper“) in 2 Aufzügen',
                'genres': ['Theatral Works (German Opera)'],
            },
            'playlist_count': 38,
        },
        {
            'url': 'https://kv.mozarteum.at/de/work/introduction-zu-hilfe-zu-hilfe-sonst-bin-ich-verloren-7146',
            'info_dict': {
                'id': '7146',
                'display_id': 'introduction-zu-hilfe-zu-hilfe-sonst-bin-ich-verloren',
                'title': '1. Introduction: Zu Hilfe! zu Hilfe! sonst bin ich verloren - Allegro – Allegretto – Allegro',
                'composers': ['Wolfgang Amadé Mozart'],
                'artists': ['Wolfgang Amadé Mozart'],
                'genres': ['Vocal Music (Quartet)'],
            },
            'playlist_count': 2,
        },
        {
            'url': 'https://kv.mozarteum.at/en/work/eine-kleine-nachtmusik-6049',
            'info_dict': {
                'id': '6049',
                'display_id': 'eine-kleine-nachtmusik',
                'alt_title': 'Eine kleine Nachtmusik',
                'title': 'Eine kleine Nachtmusik - Divertimento in G für Streichinstrumente (Fragment)',
                'composers': ['Wolfgang Amadé Mozart'],
                'artists': ['Wolfgang Amadé Mozart'],
                'genres': ['Serenade Music (Serenade)', 'Serenade'],
            },
            'playlist_count': 4,
            'params': {
                'extractor_args': {
                    'mozarteum': {
                        'lang': ['de'],
                    },
                },
            },
        },
        {
            'url': 'https://kv.mozarteum.at/en/work/eine-kleine-nachtmusik-6049',
            'md5': '88e4723c1c631a88adc627d09223b207',
            'info_dict': {
                'id': '6049',
                'display_id': 'eine-kleine-nachtmusik',
                'alt_title': 'A Little Night Music',
                'ext': 'mp3',
                'title': 'Eine kleine Nachtmusik [A Little Night Music] - Divertimento in G for strings (fragment)',
                'track': 'Eine kleine Nachtmusik [A Little Night Music] - Divertimento in G for strings (fragment)',
                'composers': ['Wolfgang Amadé Mozart'],
                'artists': ['Wolfgang Amadé Mozart'],
                'genres': ['Serenade Music (Serenade)', 'Serenade'],
            },
            'params': {
                'noplaylist': True,
            },
        },
        {
            'url': 'https://dme.mozarteum.at/kv/app/source/opusDetailISM.html?workID=6049&lang=de',
            'info_dict': {
                'id': '6049',
                'title': 'Eine kleine Nachtmusik - Divertimento in G für Streichinstrumente (Fragment)',
                'alt_title': 'Eine kleine Nachtmusik',
                'composers': ['Wolfgang Amadé Mozart'],
                'artists': ['Wolfgang Amadé Mozart'],
                'genres': ['Serenade Music (Serenade)', 'Serenade'],
            },
            'playlist_count': 4,
        },
        {
            'url': 'https://dme.mozarteum.at/kv/app/source/opusDetailISM.html?workID=6050&lang=de',
            'md5': '88e4723c1c631a88adc627d09223b207',
            'info_dict': {
                'id': '6050',
                'ext': 'mp3',
                'title': '1. Allegro',
                'composers': ['Wolfgang Amadé Mozart'],
                'artists': ['Wolfgang Amadé Mozart'],
                'genres': ['Serenade Music (Serenade)', 'Serenade'],
                'track': '1. Allegro',
                'track_number': 1,
                'track_id': '1',
            },
        },
        {
            'url': 'https://dme.mozarteum.at/kv/app/source/opusDetailISM.html?workID=7137&lang=de',
            'info_dict': {
                'id': '7137',
                'title': 'Die Zauberflöte - Singspiel („Große Oper“) in 2 Aufzügen',
                'genres': ['Theatral Works (German Opera)'],
            },
            'playlist_count': 38,
        },
        {
            'url': 'https://kv.mozarteum.at/de/work/introduction-zu-hilfe-zu-hilfe-sonst-bin-ich-verloren-7146',
            'info_dict': {
                'id': '7146',
                'display_id': 'introduction-zu-hilfe-zu-hilfe-sonst-bin-ich-verloren',
                'title': '1. Introduction: Zu Hilfe! zu Hilfe! sonst bin ich verloren - Allegro – Allegretto – Allegro',
                'composers': ['Wolfgang Amadé Mozart'],
                'artists': ['Wolfgang Amadé Mozart'],
                'genres': ['Vocal Music (Quartet)'],
            },
            'playlist_count': 2,
        },
    ]

    @staticmethod
    def _get_persons(work_info: dict):
        def get_person_name(person: dict):
            return (person.get('firstName', '') + ' ' + person.get('lastName', '')).strip()

        return traverse_obj(
            work_info,
            {
                'artists': ('persons', ..., {get_person_name}, {str}, filter),
                'composers': (
                    'persons',
                    lambda _, v: traverse_obj(v, ('role', 'role_mei')) == 'composer',
                    {get_person_name},
                    {str},
                    filter,
                ),
                'genres': ('genres', ..., 'lang', 'EN', {str}, filter),
            },
        )

    @staticmethod
    def _get_title(info, parent_id: int | None = None, lang: str = ''):
        kv_title = (
            traverse_obj(info, ('kv_title', 'lang', (lang.upper(), 'EN', 'DE'), any, {str}))
            .replace('\r\n', ' - ')
            .replace('$', '')
        )
        if kv_title:
            return kv_title

        movmnr, movmnr_suff = traverse_obj(
            info,
            (
                'is_partof',
                0 if parent_id is None else (lambda _, v: v['work_id'] == parent_id, any),
                ('movmnr', 'movmnr_suff'),
            ),
        )
        movement, vocal_title, tempo = traverse_obj(info, (('movement', 'vocal_title', 'tempo'),))

        title = movement
        if movmnr:
            title = movmnr + movmnr_suff + '. ' + title

        if movement and vocal_title:
            title += ': '

        title += vocal_title

        if (movement or vocal_title) and tempo:
            title += ' - '

        title += tempo

        return title

    def _process_entry_info(self, entry_info: dict, parent_id: int | None = None, lang: str = ''):
        filename = traverse_obj(entry_info, ('audio', 'filename', {str_or_none}))
        if filename is None:  # Some works/workparts have no audio available
            return None

        title = self._get_title(entry_info, parent_id, lang=lang)

        movement_info = traverse_obj(
            entry_info,
            (
                'is_partof',
                0 if parent_id is None else (lambda _, v: v['work_id'] == parent_id, any),
                ('movmnr', 'movmnr_suff'),
            ),
        )
        movmnr, movmnr_suff = movement_info or (None, None)

        kwargs = self._get_persons(entry_info)
        if movmnr:
            kwargs['track_number'] = int_or_none(movmnr)
            kwargs['track_id'] = str_or_none(movmnr + movmnr_suff)

        return {
            'ext': 'mp3',
            'vcodec': 'none',
            'id': traverse_obj(entry_info, ('work_id', {str_or_none})),
            'url': f'https://dme.mozarteum.at/DME/objs/audiorecs/{filename}',
            'title': title,
            'alt_title': traverse_obj(
                entry_info,
                (
                    'nicknames',
                    'alias',
                    ('lang', 'new_kv'),
                    any,
                    (lang.upper(), 'EN', 'DE'),
                    any,
                    {str_or_none},
                ),
            ),
            'track': title,
            **kwargs,
        }

    def _flatten_work(
        self, work_info: dict, parent_id: int | None = None, no_playlist: bool = False, lang: str = '',
    ) -> list:
        work_id = traverse_obj(work_info, 'work_id', {int})

        entries = []
        parent_url = traverse_obj(work_info, ('audio', 'filename', {str_or_none}))
        seen_parent_url = False

        for child_id in traverse_obj(work_info, ('has_parts', ..., 'work_id', {int})):
            child_info = self._download_json(
                f'https://dme.mozarteum.at/digital-editions/api/work-info/{child_id}',
                child_id,
            )

            if not seen_parent_url:
                child_url = traverse_obj(child_info, ('audio', 'filename', {str_or_none}))
                if child_url == parent_url:
                    seen_parent_url = True

            entries += self._flatten_work(child_info, parent_id=work_id, lang=lang)

        # sometimes, the parent and one of its children (different IDs) point to the same audio file
        # When downloading a playlist, the child entry should be selected because it has more fitting
        # metadata for the other playlist entries. When downloading only a video, the parent should be selected
        if not seen_parent_url or no_playlist:
            processed = self._process_entry_info(work_info, parent_id, lang=lang)
            if processed is not None:
                entries = [processed, *entries]

        return entries

    def _real_extract(self, url):
        work_id = self._match_id(url)
        work_display_id = self._match_valid_url(url).groupdict().get('display_id', '').rstrip('-') or None

        lang = self._match_valid_url(url).groupdict().get('lang', '').lstrip('/')
        if lang == '':
            m = re.search(r'lang=(?P<lang>[a-z]{2})', url)
            if m and m.groupdict().get('lang'):
                lang = m.groupdict().get('lang')

        # if language is given as extractor argument, override the language from the url
        # supported values: en (english), de (german)
        lang = self._configuration_arg('lang', ie_key='mozarteum', default=(lang,))[-1]

        work_info = self._download_json(f'https://dme.mozarteum.at/digital-editions/api/work-info/{work_id}', work_id)

        entries = self._flatten_work(work_info, no_playlist=self.get_param('noplaylist'), lang=lang)

        yes_playlist = False
        if len(entries) > 1:
            yes_playlist = self._yes_playlist(playlist_id=work_id, video_id=work_id)

        if yes_playlist:
            return {
                '_type': 'playlist',
                'id': str(work_id),
                'display_id': str_or_none(work_display_id),
                'title': self._get_title(work_info, lang=lang),
                'alt_title': traverse_obj(
                    work_info,
                    (
                        'nicknames',
                        'alias',
                        'lang',
                        (lang.upper(), 'EN', 'DE'),
                        any,
                        {str_or_none},
                    ),
                ),
                'entries': entries,
                **self._get_persons(work_info),
            }
        else:
            return entries[0] | {
                'display_id': str_or_none(work_display_id),
            }
