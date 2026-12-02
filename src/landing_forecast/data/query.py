vision_query = """
SELECT rayvarzid,
       month as shmonth,
       qty
        FROM etl.AMARDB.qv.Vision9
WHERE RevName = '{vision_revname}'
"""


params_query = """
                    DECLARE @maxsh INT = (SELECT ShMonth FROM etl.pbi.cd.DimBaseDates
                                        WHERE DateG = (SELECT MAX(Date) FROM ETL.pbi.pbi.DailyBranchSales))

                    DECLARE @revname NVARCHAR(18)

                    SELECT @revname = RevName FROM etl.AMARDB.sale.TargetHdr
                                       WHERE TargetHdrId = {revid}

                    DECLARE @lastActiveBudgetDemand NVARCHAR(18) = 
										(SELECT RevName FROM etl.AMARDB.sale.TargetHdr 
										WHERE TargetHdrId = (
										SELECT  MAX(TargetHdrId) FROM etl.AMARDB.sale.TargetHdr
										WHERE  RevName like 'Demand F%' AND RevName <> @revname));
               
                    SELECT @maxsh, @revname, @lastActiveBudgetDemand
                        
                    """

actual_query = """
                    SELECT skuid as rayvarzid,
                        shmonth,
                        SUM(qty) qty
                    FROM ABDDW.SLE.SalesData
                    WHERE isBranch = 0
                        AND shmonth < {maxsh}
                    GROUP BY skuid,
                            shmonth
"""

budget_query = """
                    SELECT rayvarzid,
                        Month as shmonth,
                        qty * 1000 AS qty
                    FROM ETL.pbi.pbi.SalesMAT
                    WHERE Month >= {maxsh}
                        AND RevisionName = '{revname}';
"""

dimdate_query = """
SELECT DISTINCT IeLastDayInMonth AS date,
                        PreviousShMonth AS shmonth
                    FROM ABDETL.GNR.dimdate
                    WHERE Shyear >= 1399;
"""