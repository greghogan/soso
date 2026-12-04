"""Read lesson identity, visible title and insertion offsets without rewriting HTML."""
from dataclasses import dataclass
from html.parser import HTMLParser
import re


@dataclass
class Lesson:
    key: str
    title: str = ''
    insert_at: int = -1


class LessonParser(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.lines = [0] + [m.end() for m in re.finditer('\n', text)]
        self.classes = set()
        self.lessons = {}
        self.stack = []
        self.heading = None
        self.feed(text)
        self.close()
        if any(self.stack):
            raise ValueError('Unclosed lesson article')

    def source_offset(self):
        line, column = self.getpos()
        return self.lines[line - 1] + column

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        classes = (attrs.get('class') or '').split()
        self.classes.update(classes)
        if tag == 'article':
            lesson = None
            if 'lesson' in classes and attrs.get('id'):
                key = attrs['id']
                if key in self.lessons:
                    raise ValueError(f'Duplicate lesson ID: {key}')
                lesson = self.lessons[key] = Lesson(key)
            self.stack.append(lesson)
        elif self.stack and self.stack[-1]:
            lesson = self.stack[-1]
            if tag == 'h3' and not lesson.title:
                self.heading = lesson
            elif tag == 'details' and 'sources' in classes and lesson.insert_at < 0:
                lesson.insert_at = self.source_offset()

    def handle_data(self, data):
        if self.heading:
            self.heading.title += data

    def handle_endtag(self, tag):
        if tag == 'h3':
            self.heading = None
        if tag == 'article' and self.stack:
            lesson = self.stack.pop()
            if lesson and lesson.insert_at < 0:
                lesson.insert_at = self.source_offset()
