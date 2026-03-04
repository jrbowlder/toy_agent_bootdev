import os
from google.genai import types

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Prints content of the given file, within the given maximum amount of characters.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        required=["file_path"],
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path for desired file to be processed for content.",
            ),
        },
    ),
)

def get_file_content(working_directory, file_path):

    working_dir_abs = os.path.abspath(working_directory)

    target_path = os.path.normpath(os.path.join(working_dir_abs, file_path))

    try:
        # Will be True or Fals
        valid_target_path = os.path.commonpath([working_dir_abs, target_path]) == working_dir_abs
    
        if valid_target_path == False:
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'

        if os.path.isfile(target_path) == False:
            return f'Error: File not found or is not a regular file: "{file_path}"'

        MAX_CHARS = 10000

        with open(target_path, "r") as f:
            content = f.read(MAX_CHARS)

            # Try to read one more character
            if f.read(1):
                # File was truncated - add the message
                content += f'[...File "{file_path}" truncated at {MAX_CHARS} characters]'
            
            return content
    
    except Exception as e:
        return f"Error: {e}"
