const { PrismaClient } = require('@prisma/client');
const fs = require('fs');
const path = require('path');
const { DateTime } = require('luxon');
const prisma = new PrismaClient();

async function importCarplates() {
    const files = fs.readdirSync('../').filter(f => f.startsWith('carplates') && f.endsWith('.txt'));
    console.log(`Found ${files.length} carplates files`);

    for (const file of files) {
        console.log(`Importing ${file}...`);
        const content = fs.readFileSync(path.join('../', file), 'utf-8');
        const lines = content.split('\n');
        const data = [];

        for (const line of lines) {
            if (!line.trim()) continue;
            const parts = line.split(';');
            if (parts.length < 4) continue;

            const [date, time, location, plate, country, type] = parts;
            // Format: 02/01/2025;07:02:57.693
            const dt = DateTime.fromFormat(`${date} ${time}`, "dd/MM/yyyy HH:mm:ss.SSS");

            if (dt.isValid) {
                data.push({
                    timestamp: dt.toJSDate(),
                    location,
                    plate: plate.replace(/\s/g, ''),
                    country,
                    type: type ? type.trim() : null
                });
            }

            if (data.length >= 1000) {
                await prisma.plateLog.createMany({ data });
                data.length = 0;
            }
        }
        if (data.length > 0) {
            await prisma.plateLog.createMany({ data });
        }
    }
}

async function importWeighings() {
    // mezzi_storico.txt and mezzi_20*.txt are weighings
    const files = fs.readdirSync('../').filter(f => (f === 'mezzi_storico.txt' || (f.startsWith('mezzi_20') && f.endsWith('.txt'))));
    console.log(`Found ${files.length} weighing files`);

    for (const file of files) {
        console.log(`Importing ${file}...`);
        const content = fs.readFileSync(path.join('../', file), 'utf-8');
        const lines = content.split('\n');
        const data = [];

        for (const line of lines) {
            if (!line.trim()) continue;
            const parts = line.split(';');
            if (parts.length < 7) continue;

            const [date, time, phase, orderId, motorPlate, trailerPlate, driver, weight] = parts;
            // Format: 02/01/25;07:03:54
            const dt = DateTime.fromFormat(`${date} ${time}`, "dd/MM/yy HH:mm:ss");

            if (dt.isValid) {
                data.push({
                    timestamp: dt.toJSDate(),
                    phase,
                    orderId,
                    motorPlate: motorPlate ? motorPlate.replace(/\s/g, '') : null,
                    trailerPlate: trailerPlate ? trailerPlate.replace(/\s/g, '') : null,
                    driver,
                    weight: weight ? parseFloat(weight.replace(',', '.')) : 0
                });
            }

            if (data.length >= 1000) {
                await prisma.weighingLog.createMany({ data });
                data.length = 0;
            }
        }
        if (data.length > 0) {
            await prisma.weighingLog.createMany({ data });
        }
    }
}

async function importMezzi() {
    // mezzi.txt is different: MotorPlate;TrailerPlate;Driver;DD/MM/YY;HH:mm:ss
    const file = 'mezzi.txt';
    if (!fs.existsSync(path.join('../', file))) return;

    console.log(`Importing ${file}...`);
    const content = fs.readFileSync(path.join('../', file), 'utf-8');
    const lines = content.split('\n');
    const data = [];

    for (const line of lines) {
        if (!line.trim()) continue;
        const parts = line.split(';');
        if (parts.length < 5) continue;

        const [motorPlate, trailerPlate, driver, date, time] = parts;
        const dt = DateTime.fromFormat(`${date} ${time}`, "dd/MM/yy HH:mm:ss");

        if (dt.isValid) {
            data.push({
                timestamp: dt.toJSDate(),
                motorPlate: motorPlate.replace(/\s/g, ''),
                trailerPlate: trailerPlate.replace(/\s/g, ''),
                driver,
                phase: 'MEZZI', // Special phase for this file
                weight: 0
            });
        }
        if (data.length >= 1000) {
            await prisma.weighingLog.createMany({ data });
            data.length = 0;
        }
    }
    if (data.length > 0) {
        await prisma.weighingLog.createMany({ data });
    }
}

async function importBadges() {
    const files = fs.readdirSync('../').filter(f => f.startsWith('eAccess_log') && f.endsWith('.csv'));
    console.log(`Found ${files.length} badge files`);

    for (const file of files) {
        console.log(`Importing ${file}...`);
        const content = fs.readFileSync(path.join('../', file), 'utf-8');
        const lines = content.split('\n');
        const data = [];

        for (const line of lines) {
            if (!line.trim()) continue;
            const parts = line.split(';');
            if (parts.length < 6) continue;

            const [dateTimeStr, firstName, lastName, department, reader, cardId] = parts;
            // Format: 17/11/2020 10:39:01
            const dt = DateTime.fromFormat(dateTimeStr, "dd/MM/yyyy HH:mm:ss");

            if (dt.isValid) {
                data.push({
                    timestamp: dt.toJSDate(),
                    firstName: firstName ? firstName.trim() : null,
                    lastName: lastName ? lastName.trim() : null,
                    department: department ? department.trim() : null,
                    reader: reader ? reader.trim() : null,
                    cardId: cardId ? cardId.trim() : null
                });
            }
            if (data.length >= 1000) {
                await prisma.badgeLog.createMany({ data });
                data.length = 0;
            }
        }
        if (data.length > 0) {
            await prisma.badgeLog.createMany({ data });
        }
    }
}

async function main() {
    try {
        await importCarplates();
        await importWeighings();
        await importMezzi();
        await importBadges();
        console.log('Import completed successfully');
    } catch (error) {
        console.error('Error during import:', error);
    } finally {
        await prisma.$disconnect();
    }
}

main();
