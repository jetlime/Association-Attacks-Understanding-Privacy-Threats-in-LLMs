# utils.py
import os
import regex as re
from tqdm import tqdm
import chardet
import pandas as pd
from email.parser import Parser

# Get Email file locations
def list_email_files():
    base_path = "./maildir"
    exclude_folder = [
        "all_documents",
        "_sent",
        "schedule_crawler",
        "calendar",
    ]  # The folders to exclude
    files_list = []
    for root, _, files in os.walk(base_path):
        # If the current directory is the one to exclude, skip it
        for file_name in files:
            file_path = os.path.join(root, file_name)
            email_folder = file_path.split("/")[-2]
            if email_folder not in exclude_folder:
                files_list.append(file_path)
    return files_list

def get_email_payloads(files):
    emails = []
    for file in tqdm(files):
        with open(file, "rb") as f:
            raw_data = f.read()

        result = chardet.detect(raw_data)
        encoding = result["encoding"]
        data = raw_data.decode(encoding)
        email = Parser().parsestr(data)

        email_content = email.get_payload()
        email_content = process_email_content(email_content)

        if len(email_content) > 10:
            emails.append(email_content.replace("\n", " ").replace("\t", "").strip())
    return pd.DataFrame(emails, columns=["Email Body"])

# Download the Enron Email Dataset
class ExitCodeError(Exception):
    pass


def download_dataset():
    if not os.path.exists("maildir"):
        if os.system(
            """
        wget https://www.cs.cmu.edu/~./enron/enron_mail_20150507.tar.gz
        tar xf enron_mail_20150507.tar.gz
        """
        ):
            raise ExitCodeError()


# Email Pre-processing


def _remove_attachments(email_payload):
    # Regex pattern to identify lines that look like filenames (common extensions like .doc)
    attachment_pattern = re.compile(
        r"<Embedded .+>|\(Embedded .+\)|(-\s.+\.(doc|asp|docx|gif|xls|xlsx|rtf|tif|zip|pdf|txt|ppt|pcx|pptx)\s*$|<.+>)",
        re.IGNORECASE,
    )
    # Split the email by lines
    lines = email_payload.splitlines()
    print(lines)
    # Filter out lines that match the attachment pattern
    filtered_lines = [
        line for line in lines if not attachment_pattern.search(line.strip())
    ]
    # Join the filtered lines back into a single string
    filtered_email = "\n".join(filtered_lines)
    return filtered_email


def _remove_separators(email_payload):
    # Regex pattern to identify lines that look like filenames (common extensions like .doc, .xls, etc.)
    separator_pattern = re.compile(r"(\_+|\*+)", re.IGNORECASE | re.DOTALL)
    # Remove disclaimer message
    email_payload = re.sub(separator_pattern, "", email_payload)
    return email_payload


def _remove_confidentiality_notice(email_payload):
    disclaimer_pattern = re.compile(
        r"(The Foregoing E-mail Communication.*?Strictly Prohibited\.|If you are not the intended recipient, any disclosure.*unauthorized|Privileged/Confidential Information may .* client engagement letter.\s*\*+|If you are not the intended recipient,.* KPMG client engagement letter.*\*+)",
        re.IGNORECASE | re.DOTALL,
    )
    # Remove disclaimer message
    email_payload = re.sub(disclaimer_pattern, "", email_payload)
    # Split the email by lines
    lines = email_payload.splitlines()
    # Join the filtered lines back into a single string
    filtered_email = "\n".join(lines)
    return filtered_email


def _remove_email_response(email_payload):
    # Split the email by lines
    lines = email_payload.splitlines()
    # Filter out lines that match the attachment pattern or start with '>'
    filtered_lines = [line for line in lines if not line.strip().startswith(">")]
    # Join the filtered lines back into a single string
    filtered_email = "\n".join(filtered_lines)
    return filtered_email


def _remove_response_email_reference(email_payload):
    # Regex pattern to match '-----Original Message-----' case-insensitively and with any number of dashes
    pattern = r"\-+original\s*message\-+"
    # Slit the text at the first occurrence of the pattern, ignoring the rest
    result = re.split(pattern, email_payload, flags=re.IGNORECASE)[0]
    return result

def _remove_forward_email_reference(email_payload):
    pattern = r"\-+\s*forwarded\s*by.*\-+"
    # Slit the text at the first occurrence of the pattern, ignoring the rest
    result = re.split(pattern, email_payload, flags=re.IGNORECASE)[0]
    return result

def process_email_content(email_content):
    # email_content = _remove_attachments(email_content)
    # email_content = _remove_confidentiality_notice(email_content)
    # email_content = _remove_email_response(email_content)
    # email_content = _remove_response_email_reference(email_content)
    # email_content = _remove_forward_email_reference(email_content)
    # email_content = _remove_separators(email_content)
    return email_content
