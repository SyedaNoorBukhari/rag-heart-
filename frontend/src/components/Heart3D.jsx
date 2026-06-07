import { useEffect, useRef } from 'react'
import * as THREE from 'three'

function Heart3D() {
  const containerRef = useRef(null)

  useEffect(() => {
    if (!containerRef.current) return

    // Scene setup
    const scene = new THREE.Scene()
    scene.background = new THREE.Color(0x1a1a2e)

    const width = containerRef.current.clientWidth
    const height = containerRef.current.clientHeight
    const camera = new THREE.PerspectiveCamera(75, width / height, 0.1, 1000)
    camera.position.z = 3

    const renderer = new THREE.WebGLRenderer({ antialias: true })
    renderer.setSize(width, height)
    renderer.setPixelRatio(window.devicePixelRatio)
    containerRef.current.appendChild(renderer.domElement)

    // Create heart shape
    const heartShape = new THREE.Shape()
    const x = 0
    const y = 0

    heartShape.moveTo(x + 25, y + 25)
    heartShape.bezierCurveTo(x + 25, y + 25, x + 20, y, x + 0, y)
    heartShape.bezierCurveTo(x - 30, y, x - 30, y + 35, x - 30, y + 35)
    heartShape.bezierCurveTo(x - 30, y + 55, x - 10, y + 77, x + 25, y + 95)
    heartShape.bezierCurveTo(x + 60, y + 77, x + 80, y + 55, x + 80, y + 35)
    heartShape.bezierCurveTo(x + 80, y + 35, x + 80, y, x + 50, y)
    heartShape.bezierCurveTo(x + 35, y, x + 25, y + 25, x + 25, y + 25)

    const geometry = new THREE.ShapeGeometry(heartShape)
    geometry.scale(0.03, 0.03, 0.03)

    const material = new THREE.MeshPhongMaterial({ color: 0xff1744 })
    const heart = new THREE.Mesh(geometry, material)
    scene.add(heart)

    // Lighting
    const light = new THREE.DirectionalLight(0xffffff, 1)
    light.position.set(5, 10, 10)
    scene.add(light)

    const ambientLight = new THREE.AmbientLight(0x404040)
    scene.add(ambientLight)

    // Animation
    const animate = () => {
      requestAnimationFrame(animate)
      heart.rotation.x += 0.005
      heart.rotation.y += 0.01
      renderer.render(scene, camera)
    }
    animate()

    // Handle window resize
    const handleResize = () => {
      const newWidth = containerRef.current?.clientWidth || width
      const newHeight = containerRef.current?.clientHeight || height
      camera.aspect = newWidth / newHeight
      camera.updateProjectionMatrix()
      renderer.setSize(newWidth, newHeight)
    }

    window.addEventListener('resize', handleResize)
    return () => {
      window.removeEventListener('resize', handleResize)
      containerRef.current?.removeChild(renderer.domElement)
    }
  }, [])

  return <div ref={containerRef} className="heart-3d" />
}

export default Heart3D
