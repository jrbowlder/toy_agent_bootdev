import os
import subprocess
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Runs a given Python file.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        required=["file_path"],
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path for desired Python file to be ran."
                ),
            "args": types.Schema(
                    type=types.Type.ARRAY,
                    description="Optional arguments that can be passed into the prompt that could have an affect on running the Python file.",
                    items=types.Schema(type=types.Type.STRING),
                ),
            
        },
    ),
)

def run_python_file(working_directory, file_path, args=None):

    working_dir_abs = os.path.abspath(working_directory)
    
    target_path = os.path.normpath(os.path.join(working_dir_abs, file_path))
    

    try:
        # Will be True or Fals
        valid_target_path = os.path.commonpath([working_dir_abs, target_path]) == working_dir_abs
    
        if not valid_target_path:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        
        if not os.path.isfile(target_path):
            return f'Error: "{file_path}" does not exist or is not a regular file'

        if not target_path.endswith('.py'):
            return f'Error: "{file_path}" is not a Python file'

        command = ["python", target_path]
        
        if args:
            command.extend(args)

        result = subprocess.run(command, cwd=working_dir_abs, capture_output=True, text=True, timeout=30)

        output = []

        if result.returncode != 0:
            output.append(f"Process exited with code {result.returncode}")
        if not result.stdout and not result.stderr:
            output.append("No output produced")
        if result.stdout:
            output.append(f"STDOUT:\n{result.stdout}")
        if result.stderr:
            output.append(f"STDERR:\n{result.stderr}")
        
        
        return "\n".join(output)

    except Exception as e:
        return f"Error: executing Python file: {e}"
    
               



    
