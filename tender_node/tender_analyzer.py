import json
from pathlib import Path
import os
import mimetypes
from yandex_ai_studio_sdk import AIStudio
from tender_node.data.constants import BASE_URL, PDF_FORMATS, IMAGE_FORMATS
from tender_node.data.keys import YANDEX_API_KEY, YANDEX_FOLDER_ID, PROXYAPI_API_KEY
from tender_node.data.errors import NonPdfFileError, PDFTextIsNoneError, PDFTitlePageError
from tender_node.data.main_prompt import MAIN_PROMPT
from tender_node.data.title_page_prompt import TITLE_PAGE_PROMPT
from tender_node.data.phrases import ERROR_TEXT_1, ERROR_TEXT_2, ERROR_TEXT_3, ERROR_TEXT_7, ERROR_TEXT_8
from tender_node.functions.request_to_ai import request_to_ai
from tender_node.functions.request_to_ocr import request_to_ocr
from typing import Dict, Union, List, Optional
from openai import OpenAI
from tender_node.functions.error_decorators import error_wrapping_and_none_output
from tender_node.functions.counterparty_analyzer import CounterpartyAnalyzer
import pymupdf
import random
from tender_node.functions.error_decorators import possibility_multiple_attempts


class TenderAnalyzer:
    def __init__(
            self,
            document_path: str,
            performer_name: str,
            additional_certificates: List[str]
    ) -> None:
        self.document_path = document_path
        self.performer_name = performer_name
        self.additional_certificates = additional_certificates
        self.auth_1 = AIStudio(
            folder_id=YANDEX_FOLDER_ID,
            auth=YANDEX_API_KEY
        )
        self.auth_2 = OpenAI(
            api_key=PROXYAPI_API_KEY,
            base_url=BASE_URL
        )
        self.pdf_text = None
        self.analyzed_text = None
        self.customer_name = None

    @error_wrapping_and_none_output()
    def __mime_type(self, doc: str) -> Optional[str]:
        mime_type, other = mimetypes.guess_type(doc)
        return mime_type

    @error_wrapping_and_none_output()
    def _getting_text_from_pdf(self) -> None:
        if not self.__mime_type(self.document_path) == PDF_FORMATS:
            raise NonPdfFileError(ERROR_TEXT_1)

        self.pdf_text = request_to_ocr(
            auth=self.auth_1,
            document_path=self.document_path,
            mimetype=PDF_FORMATS
        )

    def __template_counterparty(self, title: str, goal: str) -> str:
        cp_analyzer = CounterpartyAnalyzer(inn_or_custom_name=goal)
        data = cp_analyzer.getting_information_about_organization()
        return title + json.dumps(data, ensure_ascii=False, indent=2)

    @possibility_multiple_attempts(is_stop=False)
    def __logic_creating_photo(self, file_name: str) -> None:
        document = pymupdf.open(filename=self.document_path)[0]
        mat = pymupdf.Matrix(2.0, 2.0)
        pix = document.get_pixmap(matrix=mat, alpha=False)
        pix.save(file_name)
        return None

    @error_wrapping_and_none_output()
    def _getting_customer_name(self) -> None:
        random_index = random.randint(100000, 999999)
        os.makedirs("../first_page", exist_ok=True)
        file_name = f"first_page/first_page_{random_index}.png"
        self.__logic_creating_photo(file_name=file_name)

        if not Path(file_name).is_file():
            raise PDFTitlePageError(ERROR_TEXT_3)

        text_of_title_page = request_to_ocr(
            auth=self.auth_1,
            document_path=file_name,
            mimetype=IMAGE_FORMATS[0]
        )
        self.customer_name = request_to_ai(
            auth=self.auth_2,
            main_prompt=TITLE_PAGE_PROMPT,
            user_prompt=text_of_title_page
        )

        self.pdf_text += self.__template_counterparty(
            title="---АНАЛИЗ ЗАКАЗЧИКА ТЕНДЕРА---\n",
            goal=self.customer_name
        )
        os.remove(file_name)

    @error_wrapping_and_none_output()
    def _getting_performer_name(self) -> None:
        self.pdf_text += self.__template_counterparty(
            title="---АНАЛИЗ ИСПОЛНИТЕЛЯ ТЕНДЕРА (НАС)---\n",
            goal=self.performer_name
        )

    @possibility_multiple_attempts(is_stop=False)
    def __logic_ocr(self, certificate: str) -> str:
        text = request_to_ocr(
            auth=self.auth_1,
            document_path=certificate,
            mimetype=self.__mime_type(certificate)
        )
        return text

    @error_wrapping_and_none_output()
    def _adding_performer_certificates(self) -> None:
        all_text = []
        for certificate in self.additional_certificates:
            text = self.__logic_ocr(certificate=certificate)

            if text is None:
                all_text.append(f"{certificate} - {ERROR_TEXT_7}")
            else:
                all_text.append(text)

        self.pdf_text += "---ВСЕ ПРИКРЕПЛЁННЫЕ ДОКУМЕНТЫ ИСПОЛНИТЕЛЯ ТЕНДЕРА (НАС)---\n" + "\n".join(all_text)

    @error_wrapping_and_none_output()
    def _ai_text_processing(self) -> None:
        if not self.pdf_text is None:
            self.analyzed_text = request_to_ai(
                auth=self.auth_2,
                main_prompt=MAIN_PROMPT,
                user_prompt=self.pdf_text
            )
        else:
            raise PDFTextIsNoneError(ERROR_TEXT_2)

    def _checking_text_for_json_type(self) -> Union[Dict, bool]:
        try:
            json_dict = json.loads(self.analyzed_text)
            return json_dict
        except Exception:
            return False

    def main(self) -> Union[Dict[str, str], str]:
        self._getting_text_from_pdf()
        self._getting_customer_name()
        self._adding_performer_certificates()
        self._ai_text_processing()
        final_json = self._checking_text_for_json_type()

        if (self.analyzed_text is None) or (type(final_json) == bool):
            return ERROR_TEXT_8

        return final_json