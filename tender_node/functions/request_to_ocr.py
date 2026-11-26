from yandex_ai_studio_sdk import AIStudio
from typing import Optional
from tender_node.data.constants import PDF_FORMATS, IMAGE_FORMATS
import pathlib
from tender_node.data.errors import UnsupportedFileFormatError
from tender_node.data.phrases import ERROR_TEXT_6
from .error_decorators import possibility_multiple_attempts


@possibility_multiple_attempts()
def request_to_ocr(
        auth: AIStudio,
        document_path: str,
        mimetype: str
) -> Optional[str]:
    file_bytes = pathlib.Path(document_path).read_bytes()
    ocr = auth.vision.ocr(language_codes=["ru"])
    result = ocr.run(
        content=file_bytes,
        mime_type=mimetype
    )

    if mimetype == PDF_FORMATS:
        formatted_pages = []
        for page_num, page in enumerate(result.pages, start=1):
            page_number = f"[СТРАНИЦА №{page_num}]\n"
            page_text = page.full_text
            formatted_pages.append(page_number + page_text)
        extracted_text = "\n\n".join(formatted_pages)
        return "---ТЕКСТ ВСЕЙ ДОКУМЕНТАЦИИ ТЕНДЕРА---\n" + extracted_text
    elif mimetype in IMAGE_FORMATS:
        extracted_text = "\n".join(page.full_text for page in result.pages)
        return "---ТЕКСТ ИЗОБРАЖЕНИЯ---\n" + extracted_text
    else:
        raise UnsupportedFileFormatError(ERROR_TEXT_6)