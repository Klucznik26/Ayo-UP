from core.up_image_upscale_logic import ImageUpscaleLogic


class BatchLogic:
    @staticmethod
    def run(paths: list[str], output_dir: str, scale: int, started=None, finished=None) -> list[str]:
        errors = []
        total = len(paths)
        for index, path in enumerate(paths, 1):
            if started is not None:
                started(index, total, path)
            output_path = ''
            error = ''
            try:
                output_path = ImageUpscaleLogic.process_single_image(path, output_dir, scale)
            except Exception as exc:
                error = f'{path}: {exc}'
                errors.append(error)
            if finished is not None:
                finished(index, total, path, output_path, error)
        return errors
