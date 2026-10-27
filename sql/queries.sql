-- name: route_list
-- Q01. Список маршрутов.
SELECT * FROM routes ORDER BY name;
-- name: tourist_list
-- Q02. Список туристов.
SELECT * FROM tourists ORDER BY name;
-- name: routes_by_distance
-- Q03. WHERE: открытые маршруты не длиннее ? километров.
SELECT * FROM routes WHERE is_open = 1 AND distance_km <= ?
ORDER BY distance_km;
-- name: routes_by_status
-- Q04. WHERE: маршруты с заданным признаком доступности.
SELECT * FROM routes WHERE is_open = ? ORDER BY name;
-- name: trip_list
-- Q05. JOIN: записи походов с именами маршрута и туриста.
SELECT t.*,r.name AS route_name,u.name AS tourist_name
FROM trips t JOIN routes r ON r.id=t.route_id
JOIN tourists u ON u.id=t.tourist_id ORDER BY t.date DESC,t.id;
-- name: trip_detail
-- Q06. JOIN: сведения об одном походе, ID передаётся параметром.
SELECT t.*,r.name AS route_name,u.name AS tourist_name,u.email
FROM trips t JOIN routes r ON r.id=t.route_id
JOIN tourists u ON u.id=t.tourist_id WHERE t.id=?;
-- name: route_count
-- Q07. Агрегирование: количество маршрутов.
SELECT COUNT(*) AS total_routes FROM routes;
-- name: total_distance
-- Q08. Агрегирование: общая длина открытых маршрутов.
SELECT COALESCE(SUM(distance_km),0) AS total_km,
       ROUND(AVG(distance_km),2) AS average_km
FROM routes WHERE is_open=1;
-- name: trips_by_route
-- Q09. GROUP BY: число активных выходов и людей по маршрутам.
SELECT r.id,r.name,COUNT(t.id) AS trip_count,
       COALESCE(SUM(t.people),0) AS total_people
FROM routes r LEFT JOIN trips t
ON t.route_id=r.id AND t.is_cancelled=0
GROUP BY r.id,r.name ORDER BY trip_count DESC,r.name;
-- name: trips_by_tourist
-- Q10. GROUP BY: количество активных походов у туристов.
SELECT u.id,u.name,COUNT(t.id) AS trip_count
FROM tourists u LEFT JOIN trips t
ON t.tourist_id=u.id AND t.is_cancelled=0
GROUP BY u.id,u.name ORDER BY trip_count DESC,u.name;
-- name: available_routes
-- Q11. JOIN, WHERE, GROUP BY, HAVING: места на дату для группы.
SELECT r.*,r.max_people-COALESCE(SUM(t.people),0) AS remaining_places
FROM routes r LEFT JOIN trips t
ON t.route_id=r.id AND t.date=? AND t.is_cancelled=0
WHERE r.is_open=1
GROUP BY r.id
HAVING remaining_places >= ?
ORDER BY distance_km;
-- name: popular_routes
-- Q12. HAVING: маршруты с числом активных походов не менее ?.
SELECT r.id,r.name,COUNT(t.id) AS trip_count
FROM routes r JOIN trips t ON t.route_id=r.id AND t.is_cancelled=0
GROUP BY r.id,r.name HAVING COUNT(t.id)>=?
ORDER BY trip_count DESC,r.name;
-- name: route_detail
-- Q13. WHERE: карточка маршрута по идентификатору.
SELECT * FROM routes WHERE id=?;
-- name: route_trips
-- Q14. JOIN и WHERE: связанные походы конкретного маршрута.
SELECT t.*,r.name AS route_name,u.name AS tourist_name
FROM trips t JOIN routes r ON r.id=t.route_id
JOIN tourists u ON u.id=t.tourist_id
WHERE t.route_id=? ORDER BY t.date DESC,t.id;
