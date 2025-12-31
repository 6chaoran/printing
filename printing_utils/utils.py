from tqdm.auto import tqdm
from pathlib import Path
from PIL import Image


def read_images_from_paths(image_paths) -> list[Image.Image]:
    """
    Reads images from the provided file paths.

    Args:
        image_paths (list): A list of file paths for the images.
    Returns:
        list: A list of PIL Image objects.
    """
    images = []
    for path in image_paths:
        try:
            img = Image.open(path)
            if img.mode == "RGBA":  # PDF format doesn't support RGBA, convert to RGB
                img = img.convert("RGB")
            images.append(img)
        except FileNotFoundError:
            print(f"Error: Image not found at {path}")
        except Exception as e:
            print(f"Error processing image {path}: {e}")
    return images


def combine_images_to_pdf(images: list[Image.Image], output_pdf_path):
    """
    Combines a list of image files into a single multi-page PDF using Pillow.

    Args:
        image_paths (list): A list of file paths for the images.
        output_pdf_path (str): The file path for the output PDF.
    """

    if not images:
        print("No valid images to process.")
        return

    # 2. Extract the first image (which will start the PDF)
    first_image = images[0]
    # The rest of the images are the pages to append
    append_images = images[1:]

    # 3. Save as a PDF
    try:
        first_image.save(
            output_pdf_path,
            "PDF",
            resolution=100.0,
            save_all=True,
            append_images=append_images,
        )
        print(f"Successfully created PDF: {output_pdf_path} with {len(images)} pages.")
    except Exception as e:
        print(f"Error saving PDF: {e}")


from pdf2image import convert_from_path
from PIL import Image
import os
from pathlib import Path


def _convert_pdf_to_page_images_with_blanks(
    pdf_path, dpi=200, blank_color=(255, 255, 255)  # White
):
    """
    Converts each page of a PDF into a PIL Image object and allows adding blank pages.

    Args:
        pdf_path (str): The path to the input PDF file.
        dpi (int): The resolution (dots per inch) for the rendering.
        add_blank_at_start (bool): If True, adds a blank page at the beginning.
        add_blank_at_end (bool): If True, adds a blank page at the end.
        insert_blank_after_page (int, optional): Inserts a blank page after this page number (1-indexed).
                                                e.g., 1 to insert after the first page.
        blank_color (tuple): RGB tuple for the color of the blank page (e.g., (255, 255, 255) for white).

    Returns:
        list: A list of PIL.Image objects, including any added blank pages.
    """

    print("Starting PDF to Image conversion...")
    try:
        page_images = convert_from_path(pdf_path, dpi=dpi)
        print(f"Successfully rendered {len(page_images)} pages from PDF.")
    except Exception as e:
        print(f"An error occurred during PDF rendering: {e}")
        print(
            "NOTE: Make sure Poppler is installed and accessible in your system's PATH."
        )
        return []

    if not page_images:
        print("No pages were rendered, cannot add blank page.")
        return []

    # Determine the size of the blank page from the first actual page
    # If no pages are rendered, we can't determine size, so handle that
    try:
        # Get width and height from the first rendered page
        width, height = page_images[0].size

        # Create a blank image with the determined size and specified color
        blank_image = Image.new("RGB", (width, height), color=blank_color)
    except IndexError:
        print("Could not determine page size for blank image (no pages rendered).")
        return page_images  # Return original list if no size can be determined

    # Add blank page at the end
    if len(page_images) % 2 != 0:
        page_images.append(
            blank_image.copy()
        )  # Use .copy() to avoid modifying same object
        print("Added blank page at the end.")

    print(f"Total images in list (including blanks): {len(page_images)}")
    return page_images


def combine_pdfs(pdf_dir: str | Path, output_pdf_path: str) -> None:
    output_pdf_path = Path(output_pdf_path)
    imgs = []
    for pdf in sorted(Path(pdf_dir).glob("*.pdf")):
        imgs += _convert_pdf_to_page_images_with_blanks(pdf)
    output_pdf_path.parent.mkdir(parents=True, exist_ok=True)
    combine_images_to_pdf(imgs, output_pdf_path)


from pypdf import PdfReader, PdfWriter, PageObject
from math import ceil
from pypdf import PageObject

def create_booklet(input_pdf: str, output_pdf: str) -> None:
    reader = PdfReader(input_pdf)
    writer = PdfWriter()

    pages = reader.pages
    total_pages = len(pages)

    if total_pages == 0:
        raise ValueError("Input PDF has no pages")

    # Booklet requires page count multiple of 4
    booklet_pages = ceil(total_pages / 4) * 4

    page_width = pages[0].mediabox.width
    page_height = pages[0].mediabox.height

    # scale all pages to same size
    for i in range(total_pages):
        pages[i].scale_to(page_width, page_height)


    # Pad with blank pages if needed
    padded_pages = list(pages)
    for _ in range(booklet_pages - total_pages):
        padded_pages.append(
            PageObject.create_blank_page(width=page_width, height=page_height)
        )

    left = 0
    right = booklet_pages - 1

    while left < right:
        # Front side of sheet
        sheet = PageObject.create_blank_page(width=page_width * 2, height=page_height)
        sheet.merge_translated_page(padded_pages[right], 0, 0)
        sheet.merge_translated_page(padded_pages[left], page_width, 0)
        writer.add_page(sheet)

        left += 1
        right -= 1

        # Back side of sheet
        sheet = PageObject.create_blank_page(width=page_width * 2, height=page_height)
        sheet.merge_translated_page(padded_pages[left], 0, 0)
        sheet.merge_translated_page(padded_pages[right], page_width, 0)
        writer.add_page(sheet)

        left += 1
        right -= 1

    with open(output_pdf, "wb") as f:
        writer.write(f)

def append_pdf_to_even_pages(input_pdf: str, excluded_pages: list[int] = []) -> None:
    """
    Docstring for append_pdf_to_even_pages

    Apply the page exclusion logic first. then append blank pages to make total page count even.
    output the pdf in the same directory of input_pdf with suffix "_even_pages".
    
    :param input_pdf: Description
    :type input_pdf: str
    :param output_pdf: Description
    :type output_pdf: str
    :param excluded_pages: Description
    :type excluded_pages: list[int]
    """
    reader = PdfReader(input_pdf)
    writer = PdfWriter()

    pages = reader.pages
    total_pages = len(pages)

    if total_pages == 0:
        raise ValueError("Input PDF has no pages")

    # Apply exclusion logic
    for i in range(total_pages):
        if (i + 1) not in excluded_pages:
            writer.add_page(pages[i])

    # After exclusion, check if total pages is even
    if len(writer.pages) % 2 != 0:
        page_width = pages[0].mediabox.width
        page_height = pages[0].mediabox.height
        blank_page = PageObject.create_blank_page(width=page_width, height=page_height)
        writer.add_page(blank_page)

    output_pdf = str(Path(input_pdf).with_stem(Path(input_pdf).stem + "_even_pages"))
    with open(output_pdf, "wb") as f:
        writer.write(f)
    # print output path
    print(f"Output PDF with even pages saved to: {output_pdf}")
