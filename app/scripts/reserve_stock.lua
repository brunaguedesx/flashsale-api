-- KEYS[1] = stock:available:{produto_id}
-- KEYS[2] = reservation:{reserva_id}
-- ARGV[1] = quantidade
-- ARGV[2] = dados da reserva em JSON
-- ARGV[3] = TTL em segundos

local estoque = tonumber(redis.call('GET', KEYS[1]) or '0')
local quantidade = tonumber(ARGV[1])

if estoque < quantidade then
  return 0
end

redis.call('DECRBY', KEYS[1], quantidade)
redis.call('SET', KEYS[2], ARGV[2], 'EX', ARGV[3])

return 1