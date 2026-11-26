from .getting_info_about_org import getting_info_about_org
from typing import Optional, Dict
from tender_node.data.errors import TypeCustomNameError
from tender_node.data.phrases import ERROR_TEXT_5


class CounterpartyAnalyzer:
    def __init__(self, inn_or_custom_name: int | str) -> None:
        self.inn_or_custom_name = inn_or_custom_name

    def getting_information_about_organization(self) -> Optional[Dict]:
        type_name = type(self.inn_or_custom_name)
        answer = None

        if type_name is int:
            answer = getting_info_about_org(
                your_params={
                    "inn": self.inn_or_custom_name
                }
            )
        elif type_name is str:
            records = getting_info_about_org(
                your_params={
                    "by": "name",
                    "obj": "org",
                    "query": self.inn_or_custom_name
                }
            )["Записи"]

            if records:
                answer = records[0]

        else:
            raise TypeCustomNameError(ERROR_TEXT_5)

        return answer


