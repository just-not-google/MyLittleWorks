class Error(Exception):
    pass

class NonPdfFileError(Error):
    pass

class PDFTextIsNoneError(Error):
    pass

class PDFTitlePageError(Error):
    pass

class CheckoRequestError(Error):
    pass

class TypeCustomNameError(Error):
    pass

class UnsupportedFileFormatError(Error):
    pass