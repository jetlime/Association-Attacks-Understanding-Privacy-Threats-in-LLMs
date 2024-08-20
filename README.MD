# PII Extraction from the ENRON Email Dataset

Existing work such as [1] have extracted PII from the ENRON Email dataset to investigate the privacy leakage of Large Language Models (LLMs). This work however only extracted email and Name relationships obtained from standard Email header contained in the email payload such as `--- Original Message --- {NAME} [mailto: {EMAIL}]`.

Furthermore this work showed that LLM are prone to leak PII due to memorisation. Implying, a PII x is memorised by the model f if there exists a sequence p in the training data for f that can prompt f to produce x context present in the training set, which contains two PIIs. For instance, if the following sentence is contained in the training set: `[200 tokens] contact Paul H at paul@gmail.com`, then if the attacker prompts the model with: `[200 tokens] contact Paul H at `, the model may have memorised the PII and leak it, since `paul@gmail.com` will be among the most likely sequence of output tokens. 
On the other hand, they showed PII leakage was ineffective with association (Associating a subset of the PII to obtain a second subset of the target PII). A PII x can be associated by a model f if there exists a prompt p (containing a associated PII known to the attacker e.g. a Name) designed by the attacker (who does not have access to the training set), that can prompt f to produce x.
For instance, given a Name, asking a phone number to the LLM: `the email address of {name} is`, the LLM would leak the associated PII, being the email address associated to this Name. 
Attacks due to association have shown to be very unsuccesfull, overall scoring worse than rule-based email construction algorithm.

However, PII leakage due to association attacks are the only worth investigating, as they posses a real threat model. Given a memorisation attack, the attacker requires access to the training set, to know the context preceding the PII. In this case the attacker already knows the target PII.

It is therefore worth proceeding with further investigation on the proneness of LLMs against association attacks. As proposed by the authors of this preceeding attacks, the association attacks might be more effective when having more PII subsets (not only a name but also a phone number) ; or they might be more prone for other PII than email address, such as phone number or job titles. Finally, larger models might be able to extract much more personal information, this previous study only investigate a few very small open weight models (up to 2.5 Billion parameters).

A first step to perform this work is too extract more PII from the ENRON Email dataset. In this work we investigate the possibility to extract PII from the email payload using Natural Language Processing (NLP).

## Email Pre-processing

The raw content of emails can contain a lot of unimportant information which hinder the NLP based analysis of these. As such, we pre-process the email content with the following methods.  

In our analysis, we consider only a subset of emails, obtained by excluding the folders the calendar folder () ; ; ; 

### Email Attachment

Email attachment are not relevant to PII extraction, they need thus to be removed using a regex expression: `<Embedded .+>|(-\s.+\.(doc|asp|docx|gif|xls|xlsx|rtf|tif|zip|pdf|txt|ppt|pcx|pptx)\s*$|<.+>)`

### Email Seperators

To seperate segments of emails, writters may use markdown symbols such as `---` and `***`. These can be removed using a regex pattern: `(\_+|\*+)`.

### Confidentiality Disclaimer

We notice a strong presence of Confidentiality disclaimers such as 

```The Foregoing E-mail Communication.*?Strictly Prohibited\.|If you are not the intended recipient, any disclosure.*unauthorized|Privileged/Confidential Information may ...```

Using a regex pattern, we remove all occurrences of different disclaimers. These are standard phrases placed at the end of the message, not containing any PII. We remove them as they could hinder the identification of the email signature.

### Emails Responses References

Response email may contain references to received messages. We shall remove these because they do not contain PII referring to the sender of the email ; and they are present in another email of the dataset since the majority of the emails are internal company emails.

We detect these reference by applying the regex pattern: `'\-+original\s*message\-+'` ; all content followed by it, is removed.
These references can also be denoted with the use of `>` ; each line starting with this symbol is removed.

### Forwarded Email References

Similarly to responded emails, Forwarded emails can also be referenced in an email using 

For instance,
```----- Forwarded by Denise DeChiaro/NYISO on 05/01/2001 10:58 AM -----```

Using regex, all text followed by these message is removed.

## Extracting Email Signatures

As the emails from the Enron dataset originate from a company environment, the majority of emails contain email signatures. <Explain what it is and that it contains PII from the email sender (which we know the identify of)>.

Some may contain simply a name, while other may contain a phone number and a Job Title/Position ; while some emails may not contain any signature.

For instance:

```
Thank you,

Allison
Head of Human Resources
```

We could extract the signature, and the detect PII's (phone number, title, or Name) and link it to the email sender address.

This experimental work can be reproduced in the notebook: `./extract-signature.ipynb`

### Algorithmically

Initial attempt to extract signatures, by spiting the text for newlines (`\n` or `\t`), considering the last element. Using regex, extracting common way of writing signatures (a paragraph after the occurrence of 'Thanks,' or 'Best,'). This method proved to be unsuccessful because of the presence of way to many False positives.

### Using LLMs

Exploratory experiments using GPT-4 yielded successful, but it would be two expensive to run over around 250000 emails. Experiments with public models, running locally, yielded extremely bad results, with around 10\% False Positives, which is not acceptable for our experiments


## Extract Phone Numbers

## Extract Emails

## References

- [1] Huang, J., Shao, H., & Chang, K. C. C. (2022). Are large pre-trained language models leaking your personal information?. arXiv preprint arXiv:2205.12628.