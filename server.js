import cors from 'cors';
import 'dotenv/config'; 
import express from 'express';
import mongoose from 'mongoose';
import path from 'path';
import fs from 'fs';
import userRoutes from './routes/userRoutes.js';
import tryonRoutes from './routes/tryonRoutes.js';

const app = express();

const corsOptions = {
  origin: 'http://localhost:4200',
  methods: ['GET', 'POST', 'DELETE', 'PUT', 'OPTIONS'],
  allowedHeaders: ['Content-Type', 'Authorization']
};

app.use(cors(corsOptions));

 app.use((req, res, next) => {
  if (req.method === "OPTIONS") {
    res.header("Access-Control-Allow-Origin", corsOptions.origin);
    res.header("Access-Control-Allow-Methods", corsOptions.methods.join(','));
    res.header("Access-Control-Allow-Headers", corsOptions.allowedHeaders.join(','));
    return res.sendStatus(204);
  }
  next();
});

app.use(express.json());

// Mount your routes exactly once
app.use('/api/users', userRoutes);
app.use('/api', tryonRoutes);

if (app._router && app._router.stack) {
  app._router.stack.forEach(function(r){
    if (r.route && r.route.path) {
      console.log('Route registered:', r.route.path);
    }
  });
} else {
  console.log('Router stack not ready yet');
}

const __dirname = path.resolve();
const gownsScreenshotsDir = path.join(__dirname, 'screenshots/gowns');

console.log('Serving gown screenshots from:', gownsScreenshotsDir);
app.use('/screenshots/gowns', express.static(gownsScreenshotsDir));

app.use((req, res, next) => {
  console.log(`Request method: ${req.method}, URL: ${req.originalUrl}`);
  next();
});


// API endpoint to list gown screenshots
app.get('/api/screenshots/gowns', (req, res) => {
  if (!fs.existsSync(gownsScreenshotsDir)) {
    console.warn('Gown screenshots folder does not exist:', gownsScreenshotsDir);
    return res.json([]);  
  }

  fs.readdir(gownsScreenshotsDir, (err, files) => {
    if (err) {
      console.error('Error reading screenshots folder:', err);
      return res.status(500).json({ error: 'Unable to list screenshots' });
    }

    const images = files
      .filter(f => /\.(png|jpg|jpeg)$/i.test(f))
      .map(f => `/screenshots/gowns/${f}`);

    res.json(images);
  });
});


// API endpoint to list pant screenshots
const pantsScreenshotsDir = path.join(__dirname, 'screenshots/pants');

console.log('Serving pants screenshots from:', pantsScreenshotsDir);
app.use('/screenshots/pants', express.static(pantsScreenshotsDir));

app.get('/api/screenshots/pants', (req, res) => {
  if (!fs.existsSync(pantsScreenshotsDir)) {
    console.warn('Pants screenshots folder does not exist:', pantsScreenshotsDir);
    return res.json([]); 
  }

  fs.readdir(pantsScreenshotsDir, (err, files) => {
    if (err) {
      console.error('Error reading pants screenshots folder:', err);
      return res.status(500).json({ error: 'Unable to list pants screenshots' });
    }

    const images = files
      .filter(f => /\.(png|jpg|jpeg)$/i.test(f))
      .map(f => `/screenshots/pants/${f}`);

    res.json(images);
  });
});

// API endpoint to list shirt screenshots
const shirtsScreenshotsDir = path.join(__dirname, 'screenshots/shirts');

console.log('Serving shirts screenshots from:', shirtsScreenshotsDir);
app.use('/screenshots/shirts', express.static(shirtsScreenshotsDir));

app.get('/api/screenshots/shirts', (req, res) => {
  if (!fs.existsSync(shirtsScreenshotsDir)) {
    console.warn('Shirts screenshots folder does not exist:', shirtsScreenshotsDir);
    return res.json([]); 
  }

  fs.readdir(shirtsScreenshotsDir, (err, files) => {
    if (err) {
      console.error('Error reading shirts screenshots folder:', err);
      return res.status(500).json({ error: 'Unable to list shirts screenshots' });
    }

    const images = files
      .filter(f => /\.(png|jpg|jpeg)$/i.test(f))
      .map(f => `/screenshots/shirts/${f}`);

    res.json(images);
  });
});

// API endpoint to list jewel screenshots
const jewelsScreenshotsDir = path.join(__dirname, 'screenshots/jewels');

console.log('Serving jewels screenshots from:', jewelsScreenshotsDir);
app.use('/screenshots/jewels', express.static(jewelsScreenshotsDir));

app.get('/api/screenshots/jewels', (req, res) => {
  if (!fs.existsSync(jewelsScreenshotsDir)) {
    console.warn('Jewels screenshots folder does not exist:', jewelsScreenshotsDir);
    return res.json([]);  
  }

  fs.readdir(jewelsScreenshotsDir, (err, files) => {
    if (err) {
      console.error('Error reading jewels screenshots folder:', err);
      return res.status(500).json({ error: 'Unable to list jewels screenshots' });
    }

    const images = files
      .filter(f => /\.(png|jpg|jpeg)$/i.test(f))
      .map(f => `/screenshots/jewels/${f}`);

    res.json(images);
  });
});




app.use('/api/users', userRoutes);
app.use('/api', tryonRoutes);

app.get('/', (req, res) => {
  res.send('API is running');
});


const PORT = process.env.PORT || 5000;

mongoose.connect(process.env.MONGO_URI)
  .then(() => {
    app.listen(PORT, () => {
      console.log(`Server running on port ${PORT}`);
    });
  })
  .catch((err) => {
    console.error('MongoDB connection error:', err);
  });




  
