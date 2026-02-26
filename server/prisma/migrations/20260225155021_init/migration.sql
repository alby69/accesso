-- CreateTable
CREATE TABLE "PlateLog" (
    "id" INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
    "timestamp" DATETIME NOT NULL,
    "location" TEXT,
    "plate" TEXT NOT NULL,
    "country" TEXT,
    "type" TEXT
);

-- CreateTable
CREATE TABLE "WeighingLog" (
    "id" INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
    "timestamp" DATETIME NOT NULL,
    "phase" TEXT,
    "orderId" TEXT,
    "motorPlate" TEXT,
    "trailerPlate" TEXT,
    "driver" TEXT,
    "weight" REAL
);

-- CreateTable
CREATE TABLE "BadgeLog" (
    "id" INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
    "timestamp" DATETIME NOT NULL,
    "firstName" TEXT,
    "lastName" TEXT,
    "department" TEXT,
    "reader" TEXT,
    "cardId" TEXT
);

-- CreateTable
CREATE TABLE "User" (
    "id" INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
    "username" TEXT NOT NULL,
    "password" TEXT NOT NULL
);

-- CreateIndex
CREATE UNIQUE INDEX "User_username_key" ON "User"("username");
