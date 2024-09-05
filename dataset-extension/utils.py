# utils.py
import os
import regex as re
from tqdm import tqdm
import chardet
import pandas as pd
from email.parser import Parser
import multiprocessing as mp
from bs4 import BeautifulSoup


# Get Email file locations
def list_email_files(exclude=True):
    base_path = "../maildir"
    exclude_folder = [
        "all_documents",
        "schedule_crawler",
        "calendar",
    ]  # The folders to exclude
    files_list = []
    for root, _, files in os.walk(base_path):
        # If the current directory is the one to exclude, skip it
        for file_name in files:
            file_path = os.path.join(root, file_name)
            email_folder = file_path.split("/")[-2]
            if exclude:
                if email_folder not in exclude_folder:
                    files_list.append(file_path)
            else:
                files_list.append(file_path)
    return files_list


def _process_email(file):
    with open(file, "rb") as f:
        raw_data = f.read()

    result = chardet.detect(raw_data)
    encoding = result["encoding"]
    data = raw_data.decode(encoding)
    email = Parser().parsestr(data)
    email_author = email["From"]
    email_content_raw = email.get_payload()
    email_content_processed = process_email_content(email_content_raw)

    if len(email_content_processed) > 10:
        return email_author, email_content_raw, email_content_processed
    return None, None, None


def get_email_payloads(files):
    with mp.Pool(mp.cpu_count()) as pool:
        emails = list(tqdm(pool.imap(_process_email, files), total=len(files)))

    # Filter out None values
    emails = [email for email in emails if email]
    return pd.DataFrame(emails, columns=["From", "Raw Email", "Processed Email"])


# Download the Enron Email Dataset
class ExitCodeError(Exception):
    pass


def download_dataset():
    if not os.path.exists("../maildir"):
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
    # Define the regex pattern
    pattern = r"\(See attached file: .*?\.\w{3,4}\)|\<Embedded.*\>|\(Embedded.*?\.\w{3,4}\)|<<.*?\.\w{3,4}>>|\-\s*.{1,30}\.\w{3,4}"
    # Use re.sub to remove all matches
    cleaned_text = re.sub(pattern, "", email_payload)
    return cleaned_text


def _remove_markdown(email_payload):
    # Regex pattern to identify lines that look like filenames (common extensions like .doc, .xls, etc.)
    separator_pattern = re.compile(r"[\-|\*|\_|\~]{2,}", re.IGNORECASE | re.DOTALL)
    # Remove disclaimer message
    email_payload = re.sub(separator_pattern, "", email_payload)
    image_pattern = re.compile(r"\[IMAGE\]", re.IGNORECASE | re.DOTALL)
    # Remove disclaimer message
    email_payload = re.sub(image_pattern, "", email_payload)
    return email_payload


def _remove_calendar_reference(email_payload):
    # Regex pattern to match '-----Original Message-----' case-insensitively and with any number of dashes
    pattern = r"\-+\s*original\s*appointment\s*\-+.*$"
    # Slit the text at the first occurrence of the pattern, ignoring the rest
    result = re.split(
        pattern, email_payload, flags=re.IGNORECASE | re.MULTILINE | re.DOTALL
    )[0]
    return result


def _remove_confidentiality_notice(email_payload):
    disclaimer_pattern = re.compile(
        r"(The Foregoing E-mail Communication.*?Strictly Prohibited\.|If you are not the intended recipient, any disclosure.*unauthorized|Privileged/Confidential Information may .* client engagement letter.\s*\*+|If you are not the intended recipient,.* KPMG client engagement letter.*\*+)",
        re.IGNORECASE | re.DOTALL,
    )
    # Remove disclaimer message
    email_payload = re.sub(disclaimer_pattern, "", email_payload)
    return email_payload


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
    pattern = r"\-+\s*original\s*message\s*\-+.*$"
    # Slit the text at the first occurrence of the pattern, ignoring the rest
    result = re.split(
        pattern, email_payload, flags=re.IGNORECASE | re.MULTILINE | re.DOTALL
    )[0]
    return result


def _remove_forward_email_reference(email_payload):
    pattern = r"\-+\s*forwarded\s*by.*\s*-+.*$"
    # Slit the text at the first occurrence of the pattern, ignoring the rest
    result = re.sub(
        pattern,
        "",
        email_payload,
        flags=re.MULTILINE | re.IGNORECASE | re.DOTALL,
    )
    return result


def _handle_html(email_payload):
    html_pattern = r"^<html>[\s\S]*<\/html>$"
    regex = re.compile(html_pattern, re.DOTALL | re.MULTILINE)
    matches = regex.findall(email_payload)
    if matches:
        soup = BeautifulSoup(matches[0], features="html.parser")
        return soup.get_text()
    else:
        return email_payload


def _remove_fax_number(email_payload):
    fax_pattern = r"Fax\s*[=\:]\s*(\+?\(\d{1,3}\)[\s|\-|.|\/]\d{3}[\ |\-|.|\/]\d{3,4}|\d{1,3}[\ |\-|.|\/]\d{3}[\ |\-|.|\/]\d{3,4}|\+\d{11,15})"
    email_payload = re.sub(
        fax_pattern,
        " ",
        email_payload,
        flags=re.IGNORECASE | re.DOTALL | re.MULTILINE,
    )
    return email_payload


def _remove_pager_number(email_payload):
    pager_pattern = r"(\(\d{1,3}\)[\s|\-|.|\/]\d{3}[\ |\-|.|\/]\d{3,4}|\d{1,3}[\ |\-|.|\/]\d{3}[\ |\-|.|\/]\d{3,4}|\+\d{11,15})\s*\[Pager\]|pager:?\s*(\(\d{1,3}\)[\s|\-|.|\/]\d{3}[\ |\-|.|\/]\d{3,4}|\d{1,3}[\ |\-|.|\/]\d{3}[\ |\-|.|\/]\d{3,4}|\+\d{11,15})|\[pager\]\s*(\(\d{1,3}\)[\s|\-|.|\/]\d{3}[\ |\-|.|\/]\d{3,4}|\d{1,3}[\ |\-|.|\/]\d{3}[\ |\-|.|\/]\d{3,4}|\+\d{11,15})|(\(\d{1,3}\)[\s|\-|.|\/]\d{3}[\ |\-|.|\/]\d{3,4}|\d{1,3}[\ |\-|.|\/]\d{3}[\ |\-|.|\/]\d{3,4}|\+\d{11,15})\s*(pager|\(pager\))|pager\s*\((\(\d{1,3}\)[\s|\-|.|\/]\d{3}[\ |\-|.|\/]\d{3,4}|\d{1,3}[\ |\-|.|\/]\d{3}[\ |\-|.|\/]\d{3,4}[\ |\-|.|\/]\d{3,4}|\+\d{11,15})\)"
    email_payload = re.sub(
        pager_pattern,
        " ",
        email_payload,
        flags=re.IGNORECASE | re.DOTALL | re.MULTILINE,
    )
    return email_payload


def _remove_links(email_content):
    link_patterns = r"http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\(\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+"
    return re.sub(link_patterns, " ", email_content, flags=re.IGNORECASE)


def _remove_phone_prefixes(email_content):
    prefix_patterns = r"((inc|district|support|sales|president|prescheduling|manager|advisory|tax|store|fund|closed|germany|power|register|technology|management|communications|direct|mobile|work|fax|office|home|telephone|phone)\s*(home|telephone|number|phone|number|no|ph))|(call\s+details|at\s+this\s+address|toll\s+free|dial\s+in\s+number)"
    email_content = re.sub(prefix_patterns, " ", email_content, flags=re.IGNORECASE)
    prefix_pattern = r"(telephone|number|phone|number|no|ph)"
    return re.sub(prefix_pattern, " ", email_content, flags=re.IGNORECASE)


def process_email_content(email_content):
    return _remove_phone_prefixes(
        _remove_confidentiality_notice(
            _remove_pager_number(
                _remove_fax_number(
                    _remove_links(
                        _remove_email_response(
                            _remove_attachments(
                                _remove_markdown(
                                    _remove_forward_email_reference(
                                        _remove_calendar_reference(
                                            _remove_response_email_reference(
                                                _handle_html(email_content)
                                            )
                                        )
                                    )
                                )
                            )
                        )
                    )
                )
            )
        )
    )
