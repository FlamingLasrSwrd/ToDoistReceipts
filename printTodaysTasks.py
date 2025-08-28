"""
This script is used to print the tasks for today.

It uses the Todoist API to get the tasks for today.

It then renders the tasks into an image and prints them.

It uses the PIL library to render the tasks into an image.

"""

from todoist_api_python.api import TodoistAPI
from datetime import datetime
import os
import PIL
from PIL import Image, ImageDraw, ImageFont
from config import (
    logger,
    largeFontSize, mediumFontSize, smallFontSize, titleFontPath, contentFontPath,
    imagePixelWidth, margin, bgColor, fgColor,
    dateFormat, outputDir, printEnabled, deleteImagesAfterPrint,
    todoistApiToken, taskMobileUrlScheme, defaultPrinterName
)
from printImage import printImage, sanitizeTaskTitle

# ---------- Fonts ----------
def loadTtf(size, bold=False, path=None):
    try:
        if path:
            return ImageFont.truetype(path, size)
        pilDir = os.path.dirname(PIL.__file__)
        defaultPath = os.path.join(pilDir, "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")
        return ImageFont.truetype(defaultPath, size)
    except Exception as e:
        logger.warning(f"Failed to load font {path or 'default'}: {e}")
        return ImageFont.load_default()


titleFont = loadTtf(largeFontSize, bold=True, path=titleFontPath)
descFont = loadTtf(mediumFontSize, path=contentFontPath)
labelFont = loadTtf(smallFontSize, bold=True, path=contentFontPath)
dateFont = loadTtf(mediumFontSize, path=contentFontPath)
infoFont = loadTtf(mediumFontSize, path=contentFontPath)
smallFont = loadTtf(smallFontSize, path=contentFontPath)


def lineHeight(font):
    ascent, descent = font.getmetrics()
    return ascent + descent


def wrapText(draw, text, font, maxWidth):
    words = text.split()
    lines, line = [], []
    for w in words:
        test = " ".join(line + [w])
        if draw.textlength(test, font=font) <= maxWidth:
            line.append(w)
        else:
            if line:
                lines.append(" ".join(line))
            line = [w]
    if line:
        lines.append(" ".join(line))
    return lines


# ---------------- FETCH TASKS ----------------
def getTasks(api):
    # download today's and upcoming tasks
    try:
        todaysTasks = api.filter_tasks(query="today")
        overdueTasks = api.filter_tasks(query="overdue")
        projects = api.get_projects()
        #unraveling (when the actual api calls happen)
        todaysTasks = *todaysTasks,
        todaysTasks = todaysTasks[0]

        overdueTasks = *overdueTasks,
        overdueTasks = overdueTasks[0]

        projects = *projects,
        projects = projects[0]

        # remove tasks that have been printed
        unprintedTodaysTasks = [t for t in todaysTasks if "printed" not in (t.labels or [])]
        unprintedOverdueTasks = [t for t in overdueTasks if "printed" not in (t.labels or [])]

        return unprintedTodaysTasks, unprintedOverdueTasks, projects
    except Exception as e:
        logger.error(f"Error fetching tasks: {e}")
        return [], [], []


# ---------------- RENDER IMAGE ----------------
def renderTaskImage(taskData, projectName):
    """
    Render a task image from generic task data.
    
    Args:
        taskData (dict): Dictionary containing task information with the following keys:
            - title: Task title/name
            - description: Task description (optional, defaults to "(No description)")
            - createdDate: Creation date string (optional, defaults to "N/A")
            - updatedDate: Last update date string (optional, defaults to "N/A")
            - dueDate: Due date string (optional, defaults to "N/A")
            - taskId: Unique task identifier
            - labels: List of labels (optional, defaults to empty list)
            - priority: Priority level (optional, defaults to "N/A")
        projectName (str): Name of the project this task belongs to
    """
    # Extract data from generic task dictionary with defaults
    titleText = taskData.get('title', 'Untitled Task')
    descriptionText = taskData.get('description', '(No description)')
    createdDate = taskData.get('createdDate', 'N/A')
    dueDate = taskData.get('dueDate', 'N/A')
    updatedDate = taskData.get('updatedDate', 'N/A')
    taskId = taskData.get('taskId', 'unknown')
    labels = taskData.get('labels', [])
    priority = taskData.get('priority', 'N/A')

    # ---------- Pre-calc height ----------
    contentWidth = imagePixelWidth - 2 * margin
    dummyImg = Image.new("RGB", (imagePixelWidth, 1))
    meas = ImageDraw.Draw(dummyImg)

    # ---- Pre-calc height (uses wrapped lines for title & description) ----
    titleLinesForMeasure = wrapText(meas, titleText, titleFont, contentWidth)
    descLines = wrapText(meas, descriptionText, descFont, contentWidth)

    totalHeight = margin
    totalHeight += sum(lineHeight(titleFont) + 8 for _ in titleLinesForMeasure) + 16
    totalHeight += 32  # horizontal rule
    totalHeight += sum(lineHeight(descFont) + 10 for _ in descLines) + 20
    totalHeight += lineHeight(labelFont) + 6  # date labels
    totalHeight += lineHeight(dateFont) + 20  # date values
    totalHeight += lineHeight(infoFont) * 3 + 40  # project/priority/labels
    qrSide = min(contentWidth, 400)
    totalHeight += qrSide + lineHeight(smallFont) + 40  # QR + caption + padding
    totalHeight += margin

    # ---- Canvas ----
    img = Image.new("RGB", (imagePixelWidth, totalHeight), bgColor)
    draw = ImageDraw.Draw(img)

    x = margin
    y = margin

    # ---- Title (WRAPPED DURING DRAWING STAGE) ----
    titleLines = wrapText(draw, titleText, titleFont, contentWidth)
    for line in titleLines:
        lineW = draw.textlength(line, font=titleFont)
        draw.text((x + (contentWidth - lineW) / 2, y), line, font=titleFont, fill=fgColor)
        y += lineHeight(titleFont) + 8
    y += 16

    # ---- Horizontal line ----
    draw.line((x, y, x + contentWidth, y), fill=fgColor, width=4)
    y += 32

    # ---- Description (wrapped + centered) ----
    for line in descLines:
        lw = draw.textlength(line, font=descFont)
        draw.text((x + (contentWidth - lw) / 2, y), line, font=descFont, fill=fgColor)
        y += lineHeight(descFont) + 10
    y += 20

    # ---- Dates with underlined labels (created/updated/due) ----
    dateLabels = ["created", "updated", "due"]
    dateValues = [createdDate, updatedDate, dueDate]
    colWidth = contentWidth / 3

    # Date Labels (underlined)
    for i, label in enumerate(dateLabels):
        tx = x + colWidth * i + (colWidth - draw.textlength(label, font=labelFont)) / 2
        draw.text((tx, y), label, font=labelFont, fill=fgColor)
        lw = draw.textlength(label, font=labelFont)
        lh = lineHeight(labelFont)
        draw.line((tx, y + lh, tx + lw, y + lh), fill=fgColor, width=2)
    y += lineHeight(labelFont) + 6

    # Date values
    for i, val in enumerate(dateValues):
        tx = x + colWidth * i + (colWidth - draw.textlength(val, font=dateFont)) / 2
        draw.text((tx, y), val, font=dateFont, fill=fgColor)
    y += lineHeight(dateFont) + 20

    # ---- Project / Priority / Labels (centered) ----
    projectLine = f"Project: {projectName}"
    priorityLine = f"Priority: {priority}"
    labelsLine = f"Labels: {', '.join(labels) if labels else 'None'}"

    for line in [projectLine, priorityLine, labelsLine]:
        lw = draw.textlength(line, font=infoFont)
        draw.text((x + (contentWidth - lw) / 2, y), line, font=infoFont, fill=fgColor)
        y += lineHeight(infoFont) + 10

    y += 10

    # ---- QR code ----
    qrLeft = x + (contentWidth - qrSide) // 2
    qrData = taskMobileUrlScheme + str(taskId)
    try:
        import qrcode
        qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=10, border=0)
        qr.add_data(qrData)
        qr.make(fit=True)
        qrImg = qr.make_image(fill_color="black", back_color="white").convert("RGB")
        qrImg = qrImg.resize((qrSide, qrSide), Image.NEAREST)
        img.paste(qrImg, (qrLeft, y))
    except Exception as e:
        logger.warning(f"Failed to generate QR code for task {taskId}: {e}")
        draw.rectangle((qrLeft, y, qrLeft + qrSide, y + qrSide), outline=fgColor, width=4)
        phFont = loadTtf(int(qrSide * 0.25), bold=True)
        tw = draw.textlength("QR", font=phFont)
        th = lineHeight(phFont)
        draw.text((qrLeft + (qrSide - tw) / 2, y + (qrSide - th) / 2), "QR", font=phFont, fill=fgColor)

    y += qrSide + 10

    # Caption
    caption = "Scan for details"
    cw = draw.textlength(caption, font=smallFont)
    draw.text((x + (contentWidth - cw) / 2, y), caption, font=smallFont, fill=fgColor)

    # Border
    draw.rectangle((0, 0, imagePixelWidth - 1, totalHeight - 1), outline="#dddddd")

    # Save
    outPath = os.path.join(outputDir, f"task_{taskId}.png")
    img.save(outPath)
    print(f"Saved: {outPath}")
    return outPath


def convertTodoistTaskToGeneric(task):
    """
    Convert a Todoist task object to a generic task dictionary.
    
    Args:
        task: Todoist task object
        
    Returns:
        dict: Generic task dictionary compatible with renderTaskImage
    """
    return {
        'title': sanitizeTaskTitle(task.content),
        'description': task.description or "(No description)",
        'createdDate': task.created_at.strftime(dateFormat) if task.created_at else "N/A",
        'dueDate': task.due.date.strftime(dateFormat) if task.due else "N/A",
        'updatedDate': task.updated_at.strftime(dateFormat) if task.updated_at else "N/A",
        'taskId': task.id,
        'labels': task.labels if task.labels else [],
        'priority': task.priority if task.priority else "N/A"
    }


# ---------------- MAIN ----------------
if __name__ == "__main__":
    try:
        os.makedirs(outputDir, exist_ok=True)
        api = TodoistAPI(todoistApiToken)
        todaysTasks, overdueTasks, projects = getTasks(api)
        projectMap = {p.id: p.name for p in projects}

        for taskGroup in (todaysTasks, overdueTasks):
            for task in taskGroup:
                try:
                    projectName = projectMap.get(task.project_id, "Unknown Project")
                    genericTask = convertTodoistTaskToGeneric(task)
                    imgPath = renderTaskImage(genericTask, projectName)
                    if printEnabled:
                        printImage(imgPath, defaultPrinterName)
                        # Add the "printed" label if not already present
                        labels = task.labels or []
                        if "printed" not in labels and (not task.due or not task.due.is_recurring):
                            labels.append("printed")
                            try:
                                api.update_task(task.id, labels=labels)
                                logger.info(f"Task {task.id} marked as printed.")
                            except Exception as e:
                                logger.warning(f"Failed to update task {task.id}: {e}")
                        
                        # Delete image file after successful printing if configured
                        if deleteImagesAfterPrint and os.path.exists(imgPath):
                            try:
                                os.remove(imgPath)
                                logger.info(f"Deleted image file: {imgPath}")
                            except Exception as e:
                                logger.warning(f"Failed to delete image file {imgPath}: {e}")
                except Exception as e:
                    logger.error(f"Error processing task {task.id if hasattr(task, 'id') else 'unknown'}: {e}")
                    continue
    except Exception as e:
        logger.error(f"Fatal error in main execution: {e}")
        raise