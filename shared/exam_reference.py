"""Check page-menu or index-return links in a compiled exam-reference PDF."""


def validate_page_navigation(reader, *, index_only=False):
    destinations = reader.named_destinations
    count = len(reader.pages)
    targets = {f'exam-page-{n}' for n in range(1, count + 1)}
    for n, page in enumerate(reader.pages, 1):
        current = f'exam-page-{n}'
        if current not in destinations or reader.get_destination_page_number(destinations[current]) != n - 1:
            raise ValueError(f'Exam reference page menu has an invalid destination for page {n}.')
        links = []
        for reference in page.get('/Annots', ()):
            action = reference.get_object().get('/A', {})
            if action.get('/S') == '/GoTo' and str(action.get('/D', '')).startswith('exam-page-'):
                links.append(str(action['/D']))
        expected = ({'exam-page-1'} - {current}) if index_only else (targets - {current})
        if len(links) != len(expected) or set(links) != expected:
            raise ValueError(f'Exam reference page {n} has incorrect page-navigation links.')
