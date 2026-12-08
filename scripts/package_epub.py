"""Package prepared reading-order XHTML and assets as an EPUB 3."""
import argparse
import json
import mimetypes
import uuid
from datetime import datetime, timezone
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile

OPF = "http://www.idpf.org/2007/opf"
DC = "http://purl.org/dc/elements/1.1/"
CONTAINER = """<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles><rootfile full-path="EPUB/package.opf" media-type="application/oebps-package+xml"/></rootfiles></container>"""
TYPES = {".xhtml": "application/xhtml+xml", ".ncx": "application/x-dtbncx+xml", ".css": "text/css"}


def package(config_path, destination):
    config = json.loads(config_path.read_text())
    root = config_path.parent.resolve()
    opf = ET.Element("package", xmlns=OPF, version="3.0", attrib={"unique-identifier": "uid"})
    meta = ET.SubElement(opf, "metadata", {"xmlns:dc": DC})
    ET.SubElement(meta, "dc:identifier", id="uid").text = "urn:uuid:" + str(uuid.uuid4())
    for key in ("title", "language", "creator"):
        ET.SubElement(meta, "dc:" + key).text = config[key]
    ET.SubElement(meta, "meta", property="dcterms:modified").text = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    manifest = ET.SubElement(opf, "manifest")
    spine = ET.SubElement(opf, "spine")
    files = list(dict.fromkeys([config["nav"], *config["spine"], *config["assets"]]))
    contents = {}
    for index, name in enumerate(files):
        path = (root / name).resolve()
        if not path.is_relative_to(root) or name != path.relative_to(root).as_posix():
            raise ValueError(f"Expected a relative publication path: {name}")
        media_type = TYPES.get(path.suffix) or mimetypes.guess_type(name)[0]
        if not media_type:
            raise ValueError(f"Unknown media type: {name}")
        item = ET.SubElement(manifest, "item", id=f"r{index}", href=name, attrib={"media-type": media_type})
        if name == config["nav"]:
            item.set("properties", "nav")
        if name == config.get("cover_image"):
            item.set("properties", "cover-image")
        contents[name] = path
    for name in config["spine"]:
        ET.SubElement(spine, "itemref", idref=f"r{files.index(name)}")
    with ZipFile(destination, "x", ZIP_DEFLATED) as archive:
        archive.writestr("mimetype", "application/epub+zip", compress_type=ZIP_STORED)
        archive.writestr("META-INF/container.xml", CONTAINER)
        archive.writestr("EPUB/package.opf", ET.tostring(opf, encoding="utf-8", xml_declaration=True))
        for name, path in contents.items():
            archive.write(path, "EPUB/" + name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    package(args.manifest, args.destination)
