WITH ScanLog AS ( 
   SELECT line FROM grep WHERE path = 'C:\ProgramData\Sophos\Endpoint Defense\Logs\SophosScanCoordinator.log' AND pattern = 'SophosScanCoordinator launched on behalf of' 
   UNION ALL 
   SELECT line FROM grep WHERE path = 'C:\ProgramData\Sophos\Endpoint Defense\Logs\SophosScanCoordinator.log' AND pattern = 'System Scan type' 
   UNION ALL 
   select line FROM grep WHERE path = 'C:\ProgramData\Sophos\Endpoint Defense\Logs\SophosScanCoordinator.log' AND pattern = 'A Scan summary' 
) 

SELECT 
   (SELECT SUBSTR(line, 1, INSTR(line || ' [', ' [') - 1) FROM Scanlog WHERE line LIKE ('%on behalf of%') ORDER BY line DESC LIMIT 1) AS ScanStart, 
   (SELECT REPLACE(line, RTRIM(line, REPLACE(line, ' ', '')), '') FROM Scanlog WHERE line LIKE ('%on behalf of%') ORDER BY line DESC LIMIT 1) AS TriggeredBy, 
   (SELECT REPLACE(line, RTRIM(line, REPLACE(line, ' ', '')), '') FROM Scanlog WHERE line LIKE ('%System Scan type%') ORDER BY line DESC LIMIT 1) AS ScanType, 
   CASE 
      WHEN (SELECT SUBSTR(line, 1, INSTR(line || ' [', ' [') - 1) FROM Scanlog WHERE line LIKE ('%A Scan summary%') ORDER BY line DESC LIMIT 1) > (SELECT SUBSTR(line, 1, INSTR(line || ' [', ' [') - 1) FROM Scanlog WHERE line LIKE ('%on behalf of%') ORDER BY line DESC LIMIT 1) 
      THEN (SELECT SUBSTR(line, 1, INSTR(line || ' [', ' [') - 1) FROM Scanlog WHERE line LIKE ('%A Scan summary%') ORDER BY line DESC LIMIT 1) 
      ELSE '(' ||  (SELECT SUBSTR(line, 1, INSTR(line || ' [', ' [') - 1) FROM Scanlog WHERE line LIKE ('%A Scan summary%') ORDER BY line DESC LIMIT 1) || ')' 
   END AS LastScanCompleted 
      
FROM ScanLog LIMIT 1 