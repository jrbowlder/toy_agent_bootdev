import os
from google.genai import types

schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Writes given content to a given file.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        required=["file_path", "content"],
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path of file where given content should be written to.",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="The given content that needs to be written to the file located at the given file path."
            )
        },
    ),
)

def write_file(working_directory, file_path, content):

    working_dir_abs = os.path.abspath(working_directory)
    
    target_path = os.path.normpath(os.path.join(working_dir_abs, file_path))
   
    parent_dir = os.path.dirname(target_path)

    try:
        # Will be True or Fals
        valid_target_path = os.path.commonpath([working_dir_abs, target_path]) == working_dir_abs
    
        if not valid_target_path:
            return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
        
        if os.path.isdir(target_path):
            return f'Error: Cannot write to "{file_path}" as it is a directory'
        
        os.makedirs(parent_dir, exist_ok=True)

        with open(target_path, "w") as f:
            f.write(content)

        return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
    
    except Exception as e:
        return f"Error: {e}"
