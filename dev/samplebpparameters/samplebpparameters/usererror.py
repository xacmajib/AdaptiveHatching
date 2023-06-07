from __future__ import annotations

class UserError(Exception):
    message: str

    def __init__(self, message: str):
        self.message = message

    @staticmethod
    def internal_error() -> UserError:
        return UserError(
            "Internal error: unexpected exception.\n" +
            "The build processor crashed. This is a bug.\n" +
            "We would appreciate if you filed a bug report with your vendor.\n")

    @staticmethod
    def invalid_output_directory(output_dir: str) -> UserError:
        return UserError(f"Invalid output directory: {output_dir}")

    @staticmethod
    def invalid_input_file(input_file: str) -> UserError:
        return UserError(f"Invalid input file: {input_file}")

    @staticmethod
    def invalid_parameters_file(parameters_file: str) -> UserError:
        return UserError(f"Invalid parameters file: {parameters_file}")

    @staticmethod
    def invalid_parameters_syntax() -> UserError:
        return UserError(f"Invalid parameters syntax")

    @staticmethod
    def invalid_parameters_parsing() -> UserError:
        return UserError(f"issues during parsing parameters: None")

    @staticmethod
    def invalid_generate_target(target: str) -> UserError:
        return UserError(f"Invalid generate target: {target}")

    @staticmethod
    def invalid_matamx_no_platforms() -> UserError:
        return UserError(f"No platform found")

    @staticmethod
    def invalid_matamx_multiple_platforms() -> UserError:
        return UserError(f"Expected only one platform")

    @staticmethod
    def invalid_matamx_no_part_instances() -> UserError:
        return UserError(f"No parts found on platform")