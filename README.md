# IT_360_Final_Project
A linux based digital forensics tool that is designed to generate hash values, timestamps, permission and ownership properties as well as any changes made. AI will be used to highlight any high risk changes, as well as generate a report on the findings.

## Team Members
- Alec Gordon
- Chris Vandergriff
- Matt

## Project Idea
This project involves us creating a Linux based forensics tool that monitors file integrity and detects system changes. The purpose of this tool is to help the user identify potential system tampering by tracking changes to files over time. This tool is designed to support forensic investigations by collecting and reporting evidence. The tool begins by creating a baseline of selected files and directories. During this initial scan, it records hash values, file permissions, ownership information, and timestamps for each file. This baseline serves as a trusted reference point and is stored in a read only format to preserve its integrity. All future scans will rely on this baseline to determine whether changes have been made. Any differences will be flagged and recorded. After the data is collected, AI will be used to generate a report summarizing and highlighting any findings.

