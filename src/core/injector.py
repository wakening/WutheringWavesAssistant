import importlib.util
import logging
import sys

from dependency_injector import containers, providers

from src.core import environs

logger = logging.getLogger(__name__)


def select_ocr_engine_impl():
    ocr_engine_impl = None
    try:
        # 若安装paddleocr则是用paddleocr作为ocr引擎
        if importlib.util.find_spec("paddleocr"):
            from paddleocr import PaddleOCR  # type: ignore
            from src.service.ocr_service import PaddleOcrServiceImpl
            ocr_engine_impl = PaddleOcrServiceImpl
            logger.info("paddleocr detected")
    except Exception:
        logger.exception("Failed to import PaddleOCR")
    # 默认ocr引擎
    if ocr_engine_impl is None:
        from src.service.ocr_service import RapidOcrServiceImpl
        ocr_engine_impl = RapidOcrServiceImpl
        logger.debug("rapidocr detected")
    return ocr_engine_impl


class Container(containers.DeclarativeContainer):
    from src.core.message import MessageBus, ProcessBridge

    context = providers.Dependency()  # 占位，后续覆盖成真实ctx
    keyboard_mapping = providers.Object({})
    msg_bus = providers.Singleton(MessageBus)
    proc_bridge = providers.Singleton(
        ProcessBridge,
        bus=msg_bus
    )

    if environs.local_win():
        from src.service.control_service import Win32ControlServiceImpl
        from src.service.img_service import ImgServiceImpl
        from src.service.od_service import YoloServiceImpl
        from src.service.window_service import HwndServiceImpl

        ocr_engine_impl = select_ocr_engine_impl()
        window_service = providers.Singleton(
            HwndServiceImpl,
            context=context
        )
        img_service = providers.Singleton(
            ImgServiceImpl,
            context=context,
            window_service=window_service
        )
        ocr_service = providers.Singleton(
            ocr_engine_impl,
            context=context,
            window_service=window_service,
            img_service=img_service
        )
        od_service = providers.Singleton(
            YoloServiceImpl,
            context=context,
            window_service=window_service,
            img_service=img_service
        )
        control_service = providers.Singleton(
            Win32ControlServiceImpl,
            context=context,
            window_service=window_service
        )
    else:
        from src.service.control_service import RemoteControlServiceImpl
        from src.service.img_service import RemoteImgServiceImpl
        from src.service.ocr_service import RemoteOcrServiceImpl
        from src.service.od_service import RemoteOdServiceImpl
        from src.service.window_service import RemoteWindowServiceImpl

        window_service = providers.Singleton(
            RemoteWindowServiceImpl,
            context=context
        )
        img_service = providers.Singleton(
            RemoteImgServiceImpl,
            context=context,
            window_service=window_service
        )
        ocr_service = providers.Singleton(
            RemoteOcrServiceImpl,
            context=context,
            window_service=window_service,
            img_service=img_service
        )
        od_service = providers.Singleton(
            RemoteOdServiceImpl,
            context=context,
            window_service=window_service,
            img_service=img_service
        )
        control_service = providers.Singleton(
            RemoteControlServiceImpl,
            context=context,
            window_service=window_service
        )

    def __init__(self, **kwargs):
        logger.debug("Initializing %s", self.__class__.__name__)
        super().__init__(**kwargs)

    @staticmethod
    def build(context) -> "Container":
        container = Container()
        container.context.override(providers.Object(context))
        context._container = container
        container.init_resources()
        return container
