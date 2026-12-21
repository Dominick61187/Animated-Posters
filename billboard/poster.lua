-- ==========================================================
-- ANIMATED POSTERS - CC:Tweaked monitor player
-- Usage: poster [poster-name]
-- Example: poster welcome
-- ==========================================================

local GITHUB_USER = "Dominick61187"
local REPOSITORY = "Animated-Posters"
local BRANCH = "main"

local args = { ... }
local posterName = args[1] or "poster1"

-- Keep names safe: only allow letters, numbers, underscore and hyphen.
if not posterName:match("^[%w_-]+$") then
    error("Poster name may only contain letters, numbers, _ and -")
end

local URL = "https://raw.githubusercontent.com/"
    .. GITHUB_USER .. "/" .. REPOSITORY .. "/"
    .. BRANCH .. "/advertisements/" .. posterName .. ".json"

local monitor = peripheral.find("monitor")
if not monitor then
    error("No monitor found. Connect an Advanced Monitor and try again.")
end

monitor.setTextScale(0.5)
local screenW, screenH = monitor.getSize()

local function status(message)
    term.clear()
    term.setCursorPos(1, 1)
    print("ANIMATED POSTERS")
    print("----------------")
    print(message)
end

local function downloadAnimation()
    status("Downloading " .. posterName .. "...")
    local response, err = http.get(URL, nil, true)
    if not response then
        error("Download failed: " .. tostring(err))
    end

    local body = response.readAll()
    response.close()

    local data = textutils.unserializeJSON(body)
    if type(data) ~= "table"
        or type(data.frames) ~= "table"
        or #data.frames == 0
        or type(data.width) ~= "number"
        or type(data.height) ~= "number" then
        error("Downloaded file is not a valid Animated Posters JSON file.")
    end

    return data
end

local function validateFrame(frame, animation)
    if type(frame.rows) ~= "table" or #frame.rows ~= animation.height then
        return false
    end

    for _, row in ipairs(frame.rows) do
        if type(row) ~= "string" or #row ~= animation.width
            or not row:match("^[0-9a-f]+$") then
            return false
        end
    end
    return true
end

local function drawFrame(frame, animation)
    -- Nearest-neighbour scaling lets the same poster fit different monitor sizes.
    for y = 1, screenH do
        local sourceY = math.floor((y - 1) * animation.height / screenH) + 1
        local sourceRow = frame.rows[sourceY]
        local output = {}

        for x = 1, screenW do
            local sourceX = math.floor((x - 1) * animation.width / screenW) + 1
            output[x] = sourceRow:sub(sourceX, sourceX)
        end

        local colorRow = table.concat(output)
        monitor.setCursorPos(1, y)
        monitor.blit(string.rep(" ", screenW), string.rep("0", screenW), colorRow)
    end
end

local animation = downloadAnimation()

for index, frame in ipairs(animation.frames) do
    if not validateFrame(frame, animation) then
        error("Invalid frame data at frame " .. index)
    end
end

status("Playing: " .. posterName .. "\nFrames: " .. #animation.frames)

while true do
    for _, frame in ipairs(animation.frames) do
        drawFrame(frame, animation)
        sleep(math.max(0.02, (tonumber(frame.duration) or 100) / 1000))
    end
end
