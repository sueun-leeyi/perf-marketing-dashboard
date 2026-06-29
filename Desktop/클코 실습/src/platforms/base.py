from abc import ABC, abstractmethod
from src.sheets import AdRow
from src.slack import AdResult


class AdPlatform(ABC):
    """모든 매체 플랫폼이 구현해야 하는 공통 인터페이스."""

    @abstractmethod
    def turn_on(self, ad: AdRow) -> AdResult:
        """소재명으로 광고를 찾아 활성화한다. 찾지 못하면 success=False 반환."""

    @abstractmethod
    def turn_off(self, ad: AdRow) -> AdResult:
        """소재명으로 광고를 찾아 비활성화한다. 찾지 못하면 success=False 반환."""

    def _not_found_result(self, ad: AdRow, searched_name: str) -> AdResult:
        return AdResult(
            ad_row=ad,
            success=False,
            error=f'미세팅 또는 소재명 불일치 — 확인 필요 (검색명: "{searched_name}")'
        )
