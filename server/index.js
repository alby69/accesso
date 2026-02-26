const express = require('express');
const cors = require('cors');
const { PrismaClient } = require('@prisma/client');
const { DateTime } = require('luxon');
const multer = require('multer');
const path = require('path');
const fs = require('fs');
const SMB2 = require('smb2');

const prisma = new PrismaClient();
const app = express();
const upload = multer({ dest: 'uploads/' });

app.use(cors());
app.use(express.json());

// Stats for Dashboard
app.get('/api/stats', async (req, res) => {
    try {
        const [plates, weighings, badges] = await Promise.all([
            prisma.plateLog.count(),
            prisma.weighingLog.count(),
            prisma.badgeLog.count()
        ]);
        res.json({ plates, weighings, badges });
    } catch (error) {
        res.status(500).json({ error: error.message });
    }
});

// Plate Logs
app.get('/api/plates', async (req, res) => {
    const { start, end, plate, page = 1, limit = 50 } = req.query;
    const skip = (page - 1) * limit;

    const where = {};
    if (start && end) {
        where.timestamp = {
            gte: DateTime.fromISO(start).toJSDate(),
            lte: DateTime.fromISO(end).endOf('day').toJSDate(),
        };
    }
    if (plate) {
        where.plate = { contains: plate };
    }

    const [total, data] = await Promise.all([
        prisma.plateLog.count({ where }),
        prisma.plateLog.findMany({
            where,
            skip: parseInt(skip),
            take: parseInt(limit),
            orderBy: { timestamp: 'desc' },
        }),
    ]);

    res.json({ total, data, page: parseInt(page), limit: parseInt(limit) });
});

// Weighing Logs
app.get('/api/weighings', async (req, res) => {
    const { start, end, plate, page = 1, limit = 50 } = req.query;
    const skip = (page - 1) * limit;

    const where = {};
    if (start && end) {
        where.timestamp = {
            gte: DateTime.fromISO(start).toJSDate(),
            lte: DateTime.fromISO(end).endOf('day').toJSDate(),
        };
    }
    if (plate) {
        where.OR = [
            { motorPlate: { contains: plate } },
            { trailerPlate: { contains: plate } },
        ];
    }

    const [total, data] = await Promise.all([
        prisma.weighingLog.count({ where }),
        prisma.weighingLog.findMany({
            where,
            skip: parseInt(skip),
            take: parseInt(limit),
            orderBy: { timestamp: 'desc' },
        }),
    ]);

    res.json({ total, data, page: parseInt(page), limit: parseInt(limit) });
});

// Badge Logs
app.get('/api/badges', async (req, res) => {
    const { start, end, name, page = 1, limit = 50 } = req.query;
    const skip = (page - 1) * limit;

    const where = {};
    if (start && end) {
        where.timestamp = {
            gte: DateTime.fromISO(start).toJSDate(),
            lte: DateTime.fromISO(end).endOf('day').toJSDate(),
        };
    }
    if (name) {
        where.OR = [
            { firstName: { contains: name } },
            { lastName: { contains: name } },
        ];
    }

    const [total, data] = await Promise.all([
        prisma.badgeLog.count({ where }),
        prisma.badgeLog.findMany({
            where,
            skip: parseInt(skip),
            take: parseInt(limit),
            orderBy: { timestamp: 'desc' },
        }),
    ]);

    res.json({ total, data, page: parseInt(page), limit: parseInt(limit) });
});

// Optimized Match Logic
app.get('/api/match', async (req, res) => {
    const { start, end } = req.query;
    if (!start || !end) {
        return res.status(400).json({ error: 'Start and end dates are required' });
    }

    const startTime = DateTime.fromISO(start).toJSDate();
    const endTime = DateTime.fromISO(end).endOf('day').toJSDate();

    // Fetch weighings for the period
    const weighings = await prisma.weighingLog.findMany({
        where: {
            timestamp: { gte: startTime, lte: endTime },
            phase: { not: 'MEZZI' }
        },
        orderBy: { timestamp: 'asc' }
    });

    // Group weighings by orderId
    const weighingsByOrder = {};
    weighings.forEach(w => {
        if (!weighingsByOrder[w.orderId]) {
            weighingsByOrder[w.orderId] = {
                orderId: w.orderId,
                motorPlate: w.motorPlate,
                trailerPlate: w.trailerPlate,
                driver: w.driver,
                tara: null,
                lordo: null,
                data: w.timestamp
            };
        }
        if (w.phase === 'TARA') weighingsByOrder[w.orderId].tara = w.timestamp;
        if (w.phase === 'LORDO') weighingsByOrder[w.orderId].lordo = w.timestamp;
    });

    const orders = Object.values(weighingsByOrder);

    // For each order, find matching plates in a small window
    const results = await Promise.all(orders.map(async (w) => {
        const findMatchingPlate = async (time) => {
            if (!time) return null;
            const t = DateTime.fromJSDate(time);
            return prisma.plateLog.findFirst({
                where: {
                    plate: { in: [w.motorPlate, w.trailerPlate].filter(Boolean) },
                    timestamp: {
                        gte: t.minus({ minutes: 20 }).toJSDate(),
                        lte: t.plus({ minutes: 20 }).toJSDate()
                    }
                }
            });
        };

        const [plateTara, plateLordo] = await Promise.all([
            findMatchingPlate(w.tara),
            findMatchingPlate(w.lordo)
        ]);

        return { ...w, plateTara, plateLordo };
    }));

    res.json(results);
});

// SMB Sync Logic (Placeholder/Basic implementation)
app.post('/api/smb-sync', async (req, res) => {
    const { host, username, password, share } = req.body;
    if (!host) return res.status(400).json({ error: 'Host is required' });

    const smb = new SMB2({
        host,
        username,
        password,
        share: `\\\\${host}\\${share}`
    });

    smb.readdir('', (err, files) => {
        if (err) return res.status(500).json({ error: err.message });
        res.json({ message: 'SMB connection successful', files });
        // Logic to download and import would go here
    });
});

// Upload API
app.post('/api/upload', upload.single('file'), (req, res) => {
    if (!req.file) return res.status(400).send('No file uploaded.');
    console.log('File uploaded:', req.file.path);
    res.json({ message: 'File caricato con successo', filename: req.file.filename });
});

const PORT = process.env.PORT || 3001;
app.listen(PORT, () => {
    console.log(`Server running on port ${PORT}`);
});
