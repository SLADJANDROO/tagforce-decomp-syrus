-- TF1Effects 5G.6.4: generic helpers for dense Lua arrays and strings.
-- Installed once per card into its isolated environment; usable at load time
-- and inside runtime resolve(ctx). No calls to native/PSP operations.
local M = {}

local function array(items, function_name)
    assert(type(items) == "table", function_name .. " requires an array table")
    return items
end

local function predicate(fn, function_name, optional)
    if fn == nil and optional then
        return nil
    end
    assert(type(fn) == "function", function_name .. " requires a predicate function")
    return fn
end

-- True if at least one entry is truthy / satisfies fn(value, index).
function M.any(items, fn)
    array(items, "any")
    predicate(fn, "any", true)
    for i, value in ipairs(items) do
        if (fn and fn(value, i)) or (not fn and value) then
            return true
        end
    end
    return false
end

-- True if every entry is truthy / satisfies predicate; true for {}.
function M.all(items, fn)
    array(items, "all")
    predicate(fn, "all", true)
    for i, value in ipairs(items) do
        if not ((fn and fn(value, i)) or (not fn and value)) then
            return false
        end
    end
    return true
end

function M.none(items, fn)
    return not M.any(items, fn)
end

-- == for array elements (not a deep table comparison).
-- For strings, test a literal substring (not a Lua pattern).
function M.contains(items, needle)
    if type(items) == "string" then
        assert(type(needle) == "string", "contains(string, needle) requires a string needle")
        return string.find(items, needle, 1, true) ~= nil
    end
    array(items, "contains")
    for _, value in ipairs(items) do
        if value == needle then
            return true
        end
    end
    return false
end

-- 1-based index or nil; intended for arrays.
function M.index_of(items, needle)
    array(items, "index_of")
    for i, value in ipairs(items) do
        if value == needle then
            return i
        end
    end
    return nil
end

-- First matching value and its 1-based index, or nil, nil.
function M.find(items, fn)
    array(items, "find")
    predicate(fn, "find")
    for i, value in ipairs(items) do
        if fn(value, i) then
            return value, i
        end
    end
    return nil, nil
end

-- Number of array entries; optionally only those matching a predicate.
function M.count(items, fn)
    array(items, "count")
    predicate(fn, "count", true)
    local n = 0
    for i, value in ipairs(items) do
        if not fn or fn(value, i) then
            n = n + 1
        end
    end
    return n
end

function M.filter(items, fn)
    array(items, "filter")
    predicate(fn, "filter")
    local result = {}
    for i, value in ipairs(items) do
        if fn(value, i) then
            result[#result + 1] = value
        end
    end
    return result
end

function M.map(items, fn)
    array(items, "map")
    predicate(fn, "map")
    local result = {}
    for i, value in ipairs(items) do
        local mapped = fn(value, i)
        assert(mapped ~= nil, "map predicate cannot return nil (dense arrays only)")
        result[#result + 1] = mapped
    end
    return result
end

-- Sum plain numeric entries or numeric values selected with fn(item, index).
function M.sum(items, fn)
    array(items, "sum")
    predicate(fn, "sum", true)
    local total = 0
    for i, value in ipairs(items) do
        local number = value
        if fn then number = fn(value, i) end
        assert(type(number) == "number", "sum requires numeric values")
        total = total + number
    end
    return total
end


-- Find numeric minimum/maximum by score(value, index). A nil score means
-- "unknown/not applicable" and is skipped (as with hidden monster stats).
-- Returns item, 1-based index and score; nil, nil, nil when nothing qualifies.
local function extrema(items, score, maximum)
    array(items, maximum and "max_by" or "min_by")
    predicate(score, maximum and "max_by" or "min_by")
    local best, best_index, best_score
    for i, value in ipairs(items) do
        local n = score(value, i)
        if n ~= nil then
            assert(type(n) == "number" and n == n, "min_by/max_by scores must be numbers or nil")
            if best_index == nil or (maximum and n > best_score) or
                    (not maximum and n < best_score) then
                best, best_index, best_score = value, i, n
            end
        end
    end
    return best, best_index, best_score
end

function M.max_by(items, score)
    return extrema(items, score, true)
end

function M.min_by(items, score)
    return extrema(items, score, false)
end

return M
