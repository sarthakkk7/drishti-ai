"""Reading EXIF details from a photo."""
from PIL import Image, ExifTags


def format_metadata(tag_name, value):

    if tag_name == "FNumber":
        return f"f/{float(value):.1f}"

    elif tag_name == "ExposureTime":

        exposure = float(value)

        if 0 < exposure < 1:

            reciprocal = round(1 / exposure)

            if abs(exposure - 1 / reciprocal) < 0.000001:
                return f"1/{reciprocal} sec"

        return f"{exposure} sec"

    return str(value)


def extract_photo_metadata(image_file):

    image = Image.open(image_file)
    exif_data = image.getexif()

    metadata = {}

    # Read basic metadata
    for tag_id, value in exif_data.items():

        tag_name = ExifTags.TAGS.get(tag_id, tag_id)

        if tag_name == "Model":
            metadata["Camera Model"] = str(value)

        elif tag_name == "Software":
            metadata["Editing Software"] = str(value)

        elif tag_name == "DateTime":
            metadata["Date Taken"] = str(value)

    # Read detailed camera metadata
    exif_ifd = exif_data.get_ifd(ExifTags.IFD.Exif)

    detailed_tags = {
        "DateTimeOriginal": "Capture Date",
        "ISOSpeedRatings": "ISO",
        "PhotographicSensitivity": "ISO",
        "FNumber": "Aperture",
        "ExposureTime": "Shutter Speed"
    }

    for tag_id, value in exif_ifd.items():

        tag_name = ExifTags.TAGS.get(tag_id, tag_id)

        if tag_name in detailed_tags:

            metadata[detailed_tags[tag_name]] = format_metadata(
                tag_name, value
            )

    return metadata
