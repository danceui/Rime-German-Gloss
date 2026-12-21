-- 在候选词旁显示德语释义 (数据来自 HanDeDict, CC BY-SA)
-- 开关: 方案菜单里的 "德语" (选项名 german)

local dict = nil          -- 全局缓存
local loaded_version = nil -- 已加载的版本标记

local function read_version(path)
  local f = io.open(path .. ".version", "r")
  if not f then return "" end
  local v = f:read("*l") or ""
  f:close()
  return v
end

local function load_dict()
  local path = rime_api.get_user_data_dir() .. "/lua/german_gloss.txt"
  local version = read_version(path)
  -- 对照表重新生成过才重新加载, 否则用缓存
  if dict and version == loaded_version then return dict end
  loaded_version = version
  dict = {}
  local f = io.open(path, "r")
  if not f then
    log.error("german_gloss: cannot open " .. path)
    return dict
  end
  for line in f:lines() do
    local word, gloss = line:match("^([^\t]+)\t(.+)$")
    if word then dict[word] = gloss end
  end
  f:close()
  return dict
end

local function init(env)
  load_dict()
end

local function filter(input, env)
  local enabled = env.engine.context:get_option("german")
  for cand in input:iter() do
    if enabled then
      local gloss = dict[cand.text]
      if gloss then
        local comment = cand.comment
        if comment and comment ~= "" then
          comment = comment .. " "
        else
          comment = ""
        end
        -- 繁转简得到的候选不能直接改 comment, 统一包一层 ShadowCandidate
        cand = ShadowCandidate(cand, cand.type, cand.text, comment .. "〔" .. gloss .. "〕")
      end
    end
    yield(cand)
  end
end

return { init = init, func = filter }
