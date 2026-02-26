-- CreateIndex
CREATE INDEX "PlateLog_plate_idx" ON "PlateLog"("plate");

-- CreateIndex
CREATE INDEX "PlateLog_timestamp_idx" ON "PlateLog"("timestamp");

-- CreateIndex
CREATE INDEX "WeighingLog_timestamp_idx" ON "WeighingLog"("timestamp");

-- CreateIndex
CREATE INDEX "WeighingLog_orderId_idx" ON "WeighingLog"("orderId");
