"""Check that the sample DOCX embeds every DocBook image as a PNG."""

from pathlib import PurePosixPath
import xml.etree.ElementTree as ET
from zipfile import ZipFile


def main():
    docbook = ET.parse('build/docbook/arc42/arc42.xml')
    expected = len(docbook.findall('.//{http://docbook.org/ns/docbook}imagedata'))
    if expected == 0:
        raise ValueError('The DocBook sample contains no images')

    with ZipFile('build/docx/arc42/arc42.docx') as docx:
        document = ET.fromstring(docx.read('word/document.xml'))
        relationships = ET.fromstring(docx.read('word/_rels/document.xml.rels'))
        by_id = {rel.attrib['Id']: rel for rel in relationships}
        images = document.findall(
            './/{http://schemas.openxmlformats.org/drawingml/2006/main}blip'
        )
        if len(images) != expected:
            raise ValueError(f'Expected {expected} images, found {len(images)}')

        for image in images:
            rel_id = image.attrib[
                '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed'
            ]
            rel = by_id[rel_id]
            if rel.attrib.get('TargetMode') == 'External':
                raise ValueError(f'Image {rel_id} is linked instead of embedded')
            target = PurePosixPath('word') / rel.attrib['Target']
            if target.suffix.lower() != '.png':
                raise ValueError(f'Expected PNG image, found {target}')
            if not docx.read(str(target)).startswith(b'\x89PNG\r\n\x1a\n'):
                raise ValueError(f'Invalid PNG data in {target}')

    print(f'DOCX verified: {expected} embedded PNG images')


if __name__ == '__main__':
    main()
