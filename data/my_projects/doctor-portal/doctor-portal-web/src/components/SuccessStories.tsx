import React from 'react';
import { Swiper, SwiperSlide } from 'swiper/react';
// Import Swiper styles
import 'swiper/css';
import 'swiper/css/pagination';
// import required modules
import { Pagination, Autoplay } from 'swiper/modules';
import { Paper, Typography, Avatar, Box } from '@mui/material';

const SuccessStories: React.FC = () => {
    const stories = [
        {
            before: '/images/before1.jpg',
            after: '/images/after1.jpg',
            name: 'Dr. Anirudh Deepak',
            result: 'Lost 64 kg',
            quote: 'WeGiveYouHealth saved my life by getting me in shape, safely and sustainably!'
        },
        {
            before: '/images/before2.jpg',
            after: '/images/after2.jpg',
            name: 'Dr. Sarah Johnson',
            result: 'Lost 40 kg',
            quote: 'WeGiveYouHealth saved my life by getting me in shape, safely and sustainably!'
        }
    ];

    return (
        <Box sx={{ height: 316, width: 500 }}>
            <Typography variant="h5" fontWeight="bold" gutterBottom>
                Success Stories
            </Typography>
            <Swiper
                direction={'vertical'}
                pagination={{
                    clickable: true,
                }}
                autoplay={{ delay: 3000, disableOnInteraction: false }}
                modules={[Pagination, Autoplay]}
                className="mySwiper"


            >
                {stories.map((story, index) => (
                    <SwiperSlide key={index}>
                        <Paper sx={{ p: 2, textAlign: 'center' }}>
                            <Box sx={{ display: 'flex', justifyContent: 'center', gap: 2 }}>
                                <Avatar src={story.before} sx={{ width: 80, height: 80 }} />
                                <Avatar src={story.after} sx={{ width: 80, height: 80 }} />
                            </Box>
                            <Typography variant="h6" sx={{ mt: 1 }}>
                                {story.name}
                            </Typography>
                            <Typography variant="subtitle2" color="success.main">
                                {story.result}
                            </Typography>
                            <Typography variant="body2" sx={{ mt: 1 }}>
                                “{story.quote}”
                            </Typography>
                        </Paper>
                    </SwiperSlide>
                ))}
            </Swiper>
            {/* <Swiper
        direction={'vertical'}
        pagination={{
          clickable: true,
        }}
        modules={[Pagination]}
        className="mySwiper"
      >
        <SwiperSlide>Slide 1</SwiperSlide>
        <SwiperSlide>Slide 2</SwiperSlide>
        <SwiperSlide>Slide 3</SwiperSlide>
        <SwiperSlide>Slide 4</SwiperSlide>
        <SwiperSlide>Slide 5</SwiperSlide>
        <SwiperSlide>Slide 6</SwiperSlide>
        <SwiperSlide>Slide 7</SwiperSlide>
        <SwiperSlide>Slide 8</SwiperSlide>
        <SwiperSlide>Slide 9</SwiperSlide>
      </Swiper> */}
        </Box>
    );
};

export default SuccessStories;
